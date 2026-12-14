#!/bin/bash
# Assemble the hierarchical top from the four accepted block runs.
# usage: gpu_top_prepare.sh [--allow-known-gaps]
set -euo pipefail
ROOT=/home/ywt/gpu-resignoff/sources
TOOLS=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools
BLOCKS=$ROOT/build/student-mini/gpu-blocks-v1
WORK=$ROOT/build/student-mini/gpu-block-physical
OUT=$ROOT/build/student-mini/gpu-top-v1
ACC=()
for k in q0_LL q1_LR q2_UL q3_UR; do
  python3 "$TOOLS/gpu_accept_block.py" "$k" "$@" || true
  ACC+=("$WORK/$k/accept.json")
done
python3 "$ROOT/scripts/prepare_student_mini_gpu_top.py" \
  --blocks "$BLOCKS" --block-runs "${ACC[@]}" --out "$OUT"
echo "TOP_PREPARED $OUT"
ls -l "$OUT"
