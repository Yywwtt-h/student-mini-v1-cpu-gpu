#!/usr/bin/env bash
# Bit-exact Verilator check for the P3 fast-numeric RTL modules.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT="$(cd "$HERE/../../.." && pwd)"
export COURSE_ROOT="${COURSE_ROOT:-$PROJECT/sources}"
export P3_RTL_WORK="${P3_RTL_WORK:-/tmp/p3-fast-numeric}"
mkdir -p "$P3_RTL_WORK"
python "$HERE/make_fast_numeric_vectors.py"
cd "$P3_RTL_WORK"
cp "$HERE/fast_numeric_tb.sv" .
cp "$HERE/fast_numeric_tb.cpp" .
verilator --cc --exe --build -O2 -Wno-fatal --top-module fast_numeric_tb \
  fast_numeric_tb.sv \
  "$COURSE_ROOT/shared/rtl/fp32_scale_check.sv" \
  "$COURSE_ROOT/shared/rtl/int32_scale_to_q5_11.sv" \
  "$COURSE_ROOT/shared/rtl/q22_requantize_int8.sv" \
  fast_numeric_tb.cpp --Mdir obj_fast_numeric -o fast_numeric_tb
./obj_fast_numeric/fast_numeric_tb .
