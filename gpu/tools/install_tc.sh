#!/bin/bash
exec > /home/ywt/src/install_tc.log 2>&1
set -x
S=/home/ywt/src/vortex-toolchain-prebuilt
T=/home/ywt/tools/vortex-tools
mkdir -p "$T"
extract() {
  comp="$1"
  d="$S/$comp/ubuntu/focal"
  if [ -f "$d/$comp.tar.bz2" ]; then
    tar -xjf "$d/$comp.tar.bz2" -C "$T"
  else
    cat "$d/$comp.tar.bz2".part* | tar -xj -C "$T"
  fi
}
for c in llvm-vortex verilator yosys riscv32-gnu-toolchain riscv64-gnu-toolchain sta sv2v pocl chipstar mesa-vortex; do
  [ -d "$S/$c/ubuntu/focal" ] || continue
  extract "$c"
done
for c in libcrt32 libcrt64 libc32 libc64; do
  [ -f "$S/$c/$c.tar.bz2" ] && tar -xjf "$S/$c/$c.tar.bz2" -C "$T"
done
echo "=== sizes"; du -sh "$T"/*
echo "=== versions"
"$T/llvm-vortex/bin/clang" --version | head -2 || true
"$T/verilator/bin/verilator" --version | head -1 || true
"$T/yosys/bin/yosys" -V | head -1 || true
"$T/sta/bin/sta" -version | head -1 || true
"$T/chipstar/bin/cucc" --version 2>&1 | head -3 || true
ls "$T/riscv32-gnu-toolchain/bin" | head -5 || true
echo "INSTALL_TC_DONE $(date -Is)"
