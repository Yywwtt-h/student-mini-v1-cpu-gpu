#!/bin/bash
set -euo pipefail
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
ROOT=/home/ywt/gpu-resignoff/sources
IN=${1:?in odb}
OUT=${2:?out dir}
MODE=${3:-}
mkdir -p "$OUT"
export STUDENT_MINI_ODB="$IN"
export STUDENT_MINI_OUT="$OUT/5_2_route.ant.odb"
export STUDENT_MINI_DRC="$OUT/drc.rpt"
export STUDENT_MINI_ANT="$OUT/antenna.log"
export STUDENT_MINI_MAX_LAYER=met5
export STUDENT_MINI_DRT_BATCH_SIZE=64
export PATH=/usr/bin:/bin
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
export STUDENT_MINI_ANTENNA_MODE="$MODE"
nice -n 10 /usr/bin/time -v /home/ywt/.local/bin/openroad-drtbatch -exit -no_splash -threads 2 \
  "$ROOT/integration/student-mini/antenna_round.tcl" > "$OUT/antenna.log.full" 2>&1
echo ANT_DONE
tail -30 "$OUT/antenna.log.full"
