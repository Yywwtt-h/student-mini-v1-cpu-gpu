#!/bin/bash
# Host-only equivalence test for the GPU Native Nano fast expert path.
# Requires the patched WSL source tree and the original scalar source backup.
# Usage: native_run_equiv.sh [sources_dir] [original_native_c] [patched_native_c]
set -e
S=${1:-/home/ywt/gpu-resignoff/sources}
ORIG=${2:-/home/ywt/gpu-resignoff/native-orig/student_mini_native_nano.c}
PATCHED=${3:-/home/ywt/gpu-resignoff/sources/software/student_mini_native_nano.c}
TOOLS=$(cd "$(dirname "$0")" && pwd)
OUT=/tmp/native_nano_equiv
rm -rf "$OUT"; mkdir -p "$OUT"
gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math -fPIC -shared -I"$S/software" \
  "$ORIG" "$S/software/operator_scalar.c" -o "$OUT/base.so"
gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math -fPIC -shared -I"$S/software" \
  -include "$TOOLS/fast_compat.h" -D__HIP_DEVICE_COMPILE__=1 \
  "$PATCHED" "$S/software/operator_scalar.c" -o "$OUT/fast.so"
python3 "$TOOLS/native_test_equiv.py" "$OUT/base.so" "$OUT/fast.so"
