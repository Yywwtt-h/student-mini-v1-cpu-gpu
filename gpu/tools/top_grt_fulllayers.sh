#!/bin/bash
set -x
ROOT=/home/ywt/gpu-resignoff/sources
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=$ROOT/build/student-mini/platform-physical/c792b6f5d8adb6d04dcfd013dfa9dcc56954cdebec945adf809b3d2483dc6ed5
cp -f /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/top_pre_grt_full_layers.tcl \
      "$ROOT/integration/student-mini/top_pre_grt_full_layers.tcl"
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-final-c792b6f5d8adb6d0 \
  NUM_CORES=8 OPENROAD_EXE=/home/ywt/.local/bin/openroad \
  YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT="$ROOT" GDS_FINAL_FILE= \
  PRE_GLOBAL_ROUTE_TCL="$ROOT/integration/student-mini/top_pre_grt_full_layers.tcl" 5_1_grt
echo "GRT_EXIT=$?"
ls -l "$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0/5_1_grt.odb" 2>/dev/null
