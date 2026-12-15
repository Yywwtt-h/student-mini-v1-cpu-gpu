/* Host equivalence check: baseline student_mini_scalar.c vs the GPU P3 fast
 * numeric path compiled with __HIP_DEVICE_COMPILE__ defined.  Covers all 1000
 * frozen input records plus randomized non-power-of-two P3 scales. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "include/student_mini_scalar.h"
#include "include/numeric_luts.h"

const int16_t *gpu_silu_lut_device = course_silu_q11_q6_lut;
void baseline_execute(const uint8_t *p, student_mini_result *r);
void fast_execute(const uint8_t *p, student_mini_result *r);

static uint32_t lcg(uint32_t *s) { *s = 1664525u * *s + 1013904223u; return *s; }
static float bits_float(uint32_t bits) { union { uint32_t u; float f; } v = {bits}; return v.f; }
static int scale_ok(float f) {
    union { float f; uint32_t u; } v = {f};
    return (v.u & 0x7f800000u) != 0x7f800000u && (v.u & 0x7fffffffu) != 0u &&
           f >= 0x1p-16f && f <= 0x1p16f;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s inputs.bin [random_scale_variants]\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 2; }
    fseek(f, 0, SEEK_END); long size = ftell(f); rewind(f);
    if (size <= 0 || size % STUDENT_MINI_RECORD_BYTES) return 2;
    unsigned total = (unsigned)(size / STUDENT_MINI_RECORD_BYTES);
    uint8_t *image = (uint8_t *)malloc((size_t)size);
    if (fread(image, 1, (size_t)size, f) != (size_t)size) return 2;
    fclose(f);
    unsigned variants = argc > 2 ? (unsigned)strtoul(argv[2], 0, 0) : 20000u;
    unsigned records = 0, p3_records = 0, tests = 0, failed = 0;
    uint32_t rng = 0x12345678u;
    for (unsigned n = 0; n < total; ++n) {
        const uint8_t *p = image + (size_t)n * STUDENT_MINI_RECORD_BYTES;
        student_mini_result a, b;
        baseline_execute(p, &a); fast_execute(p, &b);
        ++records; ++tests;
        if (memcmp(&a, &b, sizeof(a)) != 0) {
            fprintf(stderr, "mismatch frozen record %u\n", n); ++failed;
        }
        uint32_t op = (uint32_t)p[4] | ((uint32_t)p[5] << 8) | ((uint32_t)p[6] << 16) | ((uint32_t)p[7] << 24);
        if (op == 3) {
            ++p3_records;
            for (unsigned v = 0; v < variants; ) {
                uint8_t copy[STUDENT_MINI_RECORD_BYTES];
                memcpy(copy, p, sizeof(copy));
                uint32_t sbits[5], mant, exp, bits;
                /* randomize all five P3 scales (words 16..20); exponent 111..143 */
                for (unsigned k = 0; k < 5; ++k) {
                    mant = lcg(&rng) & 0x7fffffu;
                    exp = 111u + (lcg(&rng) % 33u);
                    bits = (exp << 23) | mant;
                    sbits[k] = bits;
                    unsigned w = 16 + k;
                    copy[4 * w + 0] = (uint8_t)bits;
                    copy[4 * w + 1] = (uint8_t)(bits >> 8);
                    copy[4 * w + 2] = (uint8_t)(bits >> 16);
                    copy[4 * w + 3] = (uint8_t)(bits >> 24);
                }
                /* Only compare cases where the two product scales consumed by
                 * course_int32_scale_to_q5_11 satisfy its contract. */
                if (!scale_ok(bits_float(sbits[0]) * bits_float(sbits[1])) ||
                    !scale_ok(bits_float(sbits[0]) * bits_float(sbits[2]))) continue;
                ++v;
                baseline_execute(copy, &a); fast_execute(copy, &b);
                ++tests;
                if (memcmp(&a, &b, sizeof(a)) != 0) {
                    if (failed < 5) {
                        fprintf(stderr, "mismatch p3 record %u variant %u scales:", n, v);
                        for (unsigned w = 16; w <= 20; ++w) {
                            uint32_t bits = (uint32_t)copy[4*w] | ((uint32_t)copy[4*w+1]<<8) |
                                ((uint32_t)copy[4*w+2]<<16) | ((uint32_t)copy[4*w+3]<<24);
                            fprintf(stderr, " %08x", bits);
                        }
                        fprintf(stderr, "\n  base status=%u count=%u out0=%04x last=%04x\n"
                                "  fast status=%u count=%u out0=%04x last=%04x\n",
                                a.status, a.count, a.output[0], a.output[a.count ? a.count-1 : 0],
                                b.status, b.count, b.output[0], b.output[b.count ? b.count-1 : 0]);
                    }
                    ++failed;
                }
            }
        }
    }
    printf("FAST_EQUIV records=%u p3_records=%u random_scale_variants=%u tests=%u failed=%u %s\n",
           records, p3_records, variants, tests, failed, failed ? "FAIL" : "PASS");
    free(image);
    return failed ? 1 : 0;
}
