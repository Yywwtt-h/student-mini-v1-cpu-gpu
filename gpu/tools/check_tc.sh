#!/bin/bash
T=/home/ywt/src/vortex-toolchain-prebuilt
echo "=== size"; du -sh "$T"
echo "=== llvm"; "$T/llvm-vortex/bin/clang" --version 2>&1 | head -2
echo "=== verilator"; "$T/verilator/bin/verilator" --version 2>&1 | head -2
echo "=== chipstar"; ls "$T/chipstar/bin" 2>/dev/null | head; "$T/chipstar/bin/cucc" --version 2>&1 | head -3
echo "=== riscv32"; ls "$T/riscv32-gnu-toolchain/bin" 2>/dev/null | head -5
echo "=== sta"; "$T/sta/bin/sta" -version 2>&1 | head -2
echo "=== yosys"; "$T/yosys/bin/yosys" -V 2>&1 | head -2
