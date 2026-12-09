#!/bin/bash
T=/home/ywt/src/vortex-toolchain-prebuilt
for d in llvm-vortex verilator yosys chipstar riscv32-gnu-toolchain sta sv2v pocl; do
  echo "=== $d"
  find "$T/$d" -maxdepth 4 -type d | head -6
done
echo "=== sample bins"
find "$T" -maxdepth 6 -type f \( -name clang -o -name verilator -o -name cucc -o -name yosys -o -name sta -o -name riscv32-unknown-elf-gcc \) | head -20
