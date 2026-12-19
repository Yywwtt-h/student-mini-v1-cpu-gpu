#!/bin/bash
# Build the bulk equivalence-only gatesim variant from the checked-in source.
# The official gatesim.cpp remains untouched; only SAIF activity recording and
# per-cycle temporary-vector reallocations are removed (event simulation,
# flop/macro model, race checks and output comparisons are unchanged).
set -euo pipefail
OUT=${1:-/home/ywt/gpu-resignoff/gate-replay/gatesim_eq3}
g++ -O3 -march=native -flto -fno-exceptions -fno-rtti -std=c++17 \
  -o "$OUT" "$(dirname "$0")/gatesim_eq.cpp"
sha256sum "$OUT" "$(dirname "$0")/gatesim_eq.cpp"
