#!/bin/bash
T=/home/ywt/src/vortex-toolchain-prebuilt
for d in llvm-vortex verilator yosys chipstar riscv32-gnu-toolchain sta sv2v; do
  echo "=== $d/focal"
  ls "$T/$d/ubuntu/focal" 2>/dev/null | head -10
  du -sh "$T/$d/ubuntu/focal" 2>/dev/null
done
echo "=== versions"
"$T/llvm-vortex/ubuntu/focal/bin/clang" --version 2>&1 | head -2
"$T/verilator/ubuntu/focal/bin/verilator" --version 2>&1 | head -1
"$T/yosys/ubuntu/focal/bin/yosys" -V 2>&1 | head -1
"$T/chipstar/ubuntu/focal/bin/cucc" --version 2>&1 | head -3
"$T/sta/ubuntu/focal/bin/sta" -version 2>&1 | head -1
ls "$T/riscv32-gnu-toolchain/ubuntu/focal/bin" 2>/dev/null | head -5
