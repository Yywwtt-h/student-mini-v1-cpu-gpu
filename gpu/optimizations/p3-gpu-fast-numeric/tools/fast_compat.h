#ifndef P3_GPU_FAST_COMPAT_H
#define P3_GPU_FAST_COMPAT_H
#include <stdint.h>
static inline uint32_t gpu_float_bits(float value) {
    union { float f; uint32_t u; } bits = {value};
    return bits.u;
}
extern const int16_t *gpu_silu_lut_device;
#define course_gpu_silu_q11 course_silu_q11
static inline uint32_t gpu_signed_magnitude_i32(int32_t value) {
    uint32_t raw = (uint32_t)value;
    uint32_t sign_mask = 0u - (raw >> 31);
    return (raw ^ sign_mask) - sign_mask;
}
static inline uint64_t gpu_signed_magnitude_i64(int64_t value) {
    uint64_t raw = (uint64_t)value;
    uint64_t sign_mask = UINT64_C(0) - (raw >> 63);
    return (raw ^ sign_mask) - sign_mask;
}
#endif
