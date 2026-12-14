#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/c792b6f5d8adb6d04dcfd013dfa9dcc56954cdebec945adf809b3d2483dc6ed5
export MIN_CLK_ROUTING_LAYER=met2
unset GLOBAL_ROUTE_USE_CUGR || true
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-final-c792b6f5d8adb6d0 \
  NUM_CORES=8 OPENROAD_EXE=/home/ywt/.local/bin/openroad \
  YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_1_grt
echo "GRT_EXIT=$?"
ls -l "$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0/5_1_grt.odb" 2>/dev/null
