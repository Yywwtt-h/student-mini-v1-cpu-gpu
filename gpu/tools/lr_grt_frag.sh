#!/bin/bash
# Rebuild LR from floorplan with fragmented macro OBS, then global route only.
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
rm -f "$R"/2_*.odb "$R"/2_*.sdc "$R"/3_*.odb "$R"/3_place.sdc "$R"/4_*.odb "$R"/4_cts.sdc
rm -f "$R"/5_*.odb "$R"/5_*.sdc "$R"/6_*.odb "$R"/6_*.sdc "$R"/6_final.def "$R"/6_final.spef "$R"/6_final.v "$R"/route.guide
rm -f "$R"/vortex_physical_top_q1.lef "$R"/vortex_physical_top_q1_typ.lib
rm -f "$L"/2_* "$L"/3_* "$L"/4_* "$L"/5_* "$L"/6_*
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-block-q1_LR NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_1_grt
echo "GRT_EXIT=$?"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/guide_check2.py 2>&1 | head -30
