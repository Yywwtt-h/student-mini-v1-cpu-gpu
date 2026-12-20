#!/bin/bash
# Build the bulk equivalence-only gatesim variant used for the Native Nano
# gate replay.  Derived from gatesim_eq.cpp; only the OpenRAM macro same-edge
# collision order is changed from write-then-read to read-then-write so that
# it matches the port trace produced by Verilator on the frozen OpenRAM
# behavioural macro model (pre-edge contents on a same-address port0
# write / port1 read collision).
set -euo pipefail
OUT=${1:-/home/ywt/gpu-resignoff/gate-replay/gatesim_eq4}
g++ -O3 -march=native -flto -fno-exceptions -fno-rtti -std=c++17 \
  -o "$OUT" "$(dirname "$0")/gatesim_eq_readold.cpp"
sha256sum "$OUT" "$(dirname "$0")/gatesim_eq_readold.cpp"
