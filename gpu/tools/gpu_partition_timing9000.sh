#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_partition_timing9000.log 2>&1
set -x
ROOT=/home/ywt/gpu-resignoff/sources
RES=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault
CFG=$ROOT/build/student-mini/gpu-flat-fault/config.mk
cd "$ROOT"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_partition_knobs.py || true
ODB=$RES/3_3_place_gp.odb
SDC=$RES/2_floorplan.sdc
SPLIT=$(cat /home/ywt/gpu-resignoff/results/split9000.txt)
export STUDENT_MINI_CRIT_THR=2.5
export STUDENT_MINI_CONE_THR=2.5
export STUDENT_MINI_MAX_NET_FANOUT=512
export STUDENT_MINI_FEEDTHROUGH_PASSES=6
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_partition_stage.py \
  "$ODB" "$SDC" "$CFG" \
  build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json \
  "$SPLIT"
echo "GPU_PARTITION_TIMING9000_DONE $(date -Is)"
