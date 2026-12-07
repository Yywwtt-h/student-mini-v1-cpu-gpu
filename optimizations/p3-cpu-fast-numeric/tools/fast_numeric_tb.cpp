#include "Vfast_numeric_tb.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>

static uint32_t hex32(const std::string &s) { return (uint32_t)std::strtoul(s.c_str(), nullptr, 16); }

int main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    auto *top = new Vfast_numeric_tb;
    const char *dir = argc > 1 ? argv[1] : ".";
    std::ifstream q5(std::string(dir) + "/q5_vectors.txt");
    std::ifstream q22(std::string(dir) + "/q22_vectors.txt");
    if (!q5 || !q22) { std::fprintf(stderr, "missing vectors\n"); return 2; }
    uint64_t n = 0, bad = 0;
    std::string a, b, c;
    while (q5 >> a >> b >> c) {
        top->value_q5_i = hex32(a);
        top->scale_q5_i = hex32(b);
        top->eval();
        int16_t got = (int16_t)(uint16_t)top->q5_o;
        int16_t exp = (int16_t)(uint16_t)hex32(c);
        if (got != exp) {
            if (bad < 10) std::printf("Q5 mismatch v=%s s=%s got=%d exp=%d\n", a.c_str(), b.c_str(), got, exp);
            ++bad;
        }
        ++n;
    }
    uint64_t n22 = 0, bad22 = 0;
    std::string d, e, f;
    while (q22 >> d >> e >> f) {
        top->value_q22_i = (uint64_t)std::strtoull(d.c_str(), nullptr, 16);
        top->scale_q22_i = hex32(e);
        top->eval();
        int8_t got = (int8_t)(uint8_t)top->q22_o;
        int8_t exp = (int8_t)(uint8_t)hex32(f);
        if (got != exp) {
            if (bad22 < 10) std::printf("Q22 mismatch v=%s s=%s got=%d exp=%d\n", d.c_str(), e.c_str(), got, exp);
            ++bad22;
        }
        ++n22;
    }
    std::printf("Q5 cases=%llu mismatches=%llu\n", (unsigned long long)n, (unsigned long long)bad);
    std::printf("Q22 cases=%llu mismatches=%llu\n", (unsigned long long)n22, (unsigned long long)bad22);
    delete top;
    return (bad == 0 && bad22 == 0) ? 0 : 1;
}
