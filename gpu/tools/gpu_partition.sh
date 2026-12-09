#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_partition2.log 2>&1
set -x
ROOT=/home/ywt/gpu-resignoff/sources
RES=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault
CFG=$ROOT/build/student-mini/gpu-flat-fault/config.mk
cd "$ROOT"
ODB=$RES/3_3_place_gp.odb
SDC=$RES/2_floorplan.sdc
# Pinwheel split (xb yl xt yr, um) from the placed cell medians of 3_3_place_gp:
# bottom 50% at y<3400, x median bottom 3962, x median top 3799 -> ~80k cells per quadrant.
SPLIT="3962 3400 3799 3400"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_partition_stage.py \
  "$ODB" "$SDC" "$CFG" \
  build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json \
  "$SPLIT"
echo "GPU_PARTITION_DONE $(date -Is)"
