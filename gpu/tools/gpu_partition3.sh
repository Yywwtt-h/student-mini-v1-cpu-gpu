#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_partition3.log 2>&1
set -x
ROOT=/home/ywt/gpu-resignoff/sources
RES=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault
CFG=$ROOT/build/student-mini/gpu-flat-fault/config.mk
cd "$ROOT"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_partition_knobs.py || true
ODB=$RES/3_3_place_gp.odb
SDC=$RES/2_floorplan.sdc
SPLIT=${SPLIT:-"3962 3400 3799 3400"}
# Min-cut refinement over every multi-quadrant net (threshold 1e9 = ignore slack weight),
# because the timing-only threshold left ~21k boundary nets and one block edge could not hold
# its 10.9k pins at any legal track pitch.
export STUDENT_MINI_CRIT_THR=1e9
export STUDENT_MINI_CONE_THR=2.5
export STUDENT_MINI_MAX_NET_FANOUT=512
export STUDENT_MINI_FEEDTHROUGH_PASSES=6
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_partition_stage.py \
  "$ODB" "$SDC" "$CFG" \
  build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json \
  "$SPLIT"
echo "GPU_PARTITION3_DONE $(date -Is)"
