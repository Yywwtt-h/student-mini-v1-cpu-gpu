#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_blocks.log 2>&1
set -x
ROOT=/home/ywt/gpu-resignoff/sources
B=$ROOT/build/student-mini/gpu-blocks-v1
RUN=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_block_run.py
export STUDENT_MINI_BLOCK_DRT_BATCH=32

python3 "$RUN" "$B/q0_LL/config.mk" q0_LL 8 > /home/ywt/gpu-resignoff/logs/block_LL.log 2>&1 &
P0=$!
python3 "$RUN" "$B/q1_LR/config.mk" q1_LR 8 > /home/ywt/gpu-resignoff/logs/block_LR.log 2>&1 &
P1=$!
wait $P0; E0=$?
wait $P1; E1=$?
echo "PAIR1_EXITS $E0 $E1"
if [ "$E0" != 0 ] || [ "$E1" != 0 ]; then echo BLOCK_PAIR1_FAILED; exit 1; fi

python3 "$RUN" "$B/q2_UL/config.mk" q2_UL 17 > /home/ywt/gpu-resignoff/logs/block_UL.log 2>&1 &
P2=$!
python3 "$RUN" "$B/q3_UR/config.mk" q3_UR 4 > /home/ywt/gpu-resignoff/logs/block_UR.log 2>&1 &
P3=$!
wait $P2; E2=$?
wait $P3; E3=$?
echo "PAIR2_EXITS $E2 $E3"
echo "GPU_BLOCKS_DONE $(date -Is)"
