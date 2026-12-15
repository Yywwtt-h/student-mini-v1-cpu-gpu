#!/bin/bash
# Host-only equivalence test for the GPU P3 fast-numeric path.
# Usage: run_fast_equiv.sh <sources_dir> <original_scalar.c> <patched_scalar.c> <inputs.bin> [variants]
set -e
S=${1:?sources dir}
ORIG=${2:?original scalar.c}
PATCHED=${3:?patched scalar.c}
INPUTS=${4:?inputs.bin}
VARIANTS=${5:-20000}
TOOLS=$(cd "$(dirname "$0")" && pwd)
BUILD=/tmp/p3_gpu_fast_equiv
rm -rf "$BUILD"; mkdir -p "$BUILD"
gcc -O2 -I"$S/software" -Dstudent_mini_execute=baseline_execute -c "$ORIG" -o "$BUILD/baseline.o"
gcc -O2 -I"$S/software" -include "$TOOLS/fast_compat.h" -D__HIP_DEVICE_COMPILE__=1 \
    -Dstudent_mini_execute=fast_execute -c "$PATCHED" -o "$BUILD/fast.o"
gcc -O2 -I"$S/software" -c "$S/software/operator_scalar.c" -o "$BUILD/operator_scalar.o"
gcc -O2 -I"$S/software" "$TOOLS/test_fast_equiv.c" "$BUILD/baseline.o" "$BUILD/fast.o" \
    "$BUILD/operator_scalar.o" -o "$BUILD/test_fast_equiv"
"$BUILD/test_fast_equiv" "$INPUTS" "$VARIANTS"
