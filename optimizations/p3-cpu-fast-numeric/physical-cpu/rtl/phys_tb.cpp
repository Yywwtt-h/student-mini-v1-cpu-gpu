#include "Vphys_tb.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    uint64_t cycles = 2000000;
    std::string input_path, stop_on;
    bool reset_low = false;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--cycles") && i + 1 < argc) cycles = std::strtoull(argv[++i], nullptr, 0);
        else if (!std::strcmp(argv[i], "--input") && i + 1 < argc) input_path = argv[++i];
        else if (!std::strcmp(argv[i], "--stop-on") && i + 1 < argc) stop_on = argv[++i];
        else if (!std::strcmp(argv[i], "--reset-low")) reset_low = true;
    }
    std::vector<uint8_t> input;
    if (!input_path.empty()) {
        std::ifstream in(input_path, std::ios::binary);
        if (!in) { std::fprintf(stderr, "cannot open %s\n", input_path.c_str()); return 2; }
        input.assign(std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>());
    }
    auto *top = new Vphys_tb;
    top->sys_clk = 0;
    top->asic_reset_i = reset_low ? 0 : 1;
    top->serial_sink_valid = 0;
    top->serial_sink_data = 0;
    top->serial_source_ready = 1;
    for (int i = 0; i < 400; ++i) { top->sys_clk = !top->sys_clk; top->eval(); }
    top->asic_reset_i = reset_low ? 1 : 0;

    size_t input_index = 0;
    bool have_byte = false;
    uint8_t current = 0;
    std::string transcript;
    uint64_t emitted = 1;
    int last_trace = -1;
    for (uint64_t cycle = 0; cycle < cycles; ++cycle) {
        if (!have_byte && input_index < input.size()) {
            current = input[input_index++];
            have_byte = true;
            top->serial_sink_valid = 1;
            top->serial_sink_data = current;
        }
        top->sys_clk = 1;
        top->eval();
        if (top->serial_source_valid && top->serial_source_ready) {
            char c = (char)(uint8_t)top->serial_source_data;
            std::cout.put(c);
            std::cout.flush();
            transcript.push_back(c);
            ++emitted;
        }
        if (have_byte && top->serial_sink_ready) {
            have_byte = false;
            top->serial_sink_valid = 0;
        }
        top->sys_clk = 0;
        top->eval();
        if ((int)top->sim_trace != last_trace) {
            last_trace = (int)top->sim_trace;
            std::fprintf(stderr, "[trace] cycle=%llu value=%d\n",
                         (unsigned long long)cycle, last_trace);
        }
        if (!stop_on.empty() && transcript.find(stop_on) != std::string::npos) {
            std::fprintf(stderr, "\nSTOP_ON after %llu cycles\n", (unsigned long long)cycle);
            break;
        }
        if ((cycle % 1000000ULL) == 0 && cycle) {
            std::fprintf(stderr, "[phys_tb] %llu cycles, serial bytes=%llu\n",
                         (unsigned long long)cycle, (unsigned long long)emitted);
        }
    }
    delete top;
    return 0;
}
