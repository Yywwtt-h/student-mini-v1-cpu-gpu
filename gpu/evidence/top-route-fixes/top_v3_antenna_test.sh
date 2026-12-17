#!/bin/bash
set -euo pipefail
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
ROOT=/home/ywt/gpu-resignoff/sources
V=student-mini-gpu-final-794b653968028600
R=$FLOW/results/sky130hd/vortex_physical_top/$V
OUT=$ROOT/build/student-mini/top-v3-ant1
mkdir -p "$OUT"
MODE=${1:-}
export STUDENT_MINI_ODB="$R/5_2_route.odb"
export STUDENT_MINI_OUT="$OUT/5_2_route.ant1.odb"
export STUDENT_MINI_DRC="$OUT/ant1_drc.rpt"
export STUDENT_MINI_ANT="$OUT/ant1_antenna.log"
export STUDENT_MINI_MAX_LAYER=met5
export STUDENT_MINI_DRT_BATCH_SIZE=64
export PATH=/usr/bin:/bin
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
export STUDENT_MINI_ANTENNA_MODE="$MODE"
nice -n 10 /usr/bin/time -v /home/ywt/.local/bin/openroad-drtbatch -exit -no_splash -threads 2 \
  "$ROOT/integration/student-mini/antenna_round.tcl" > "$OUT/antenna1.log" 2>&1
echo ANT_DONE
tail -30 "$OUT/antenna1.log"
