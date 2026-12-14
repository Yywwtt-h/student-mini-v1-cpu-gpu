#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/c792b6f5d8adb6d04dcfd013dfa9dcc56954cdebec945adf809b3d2483dc6ed5
R=$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-final-c792b6f5d8adb6d0 \
  NUM_CORES=8 OPENROAD_EXE=/home/ywt/.local/bin/openroad \
  YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_2_route finish
echo "DRT_EXIT=$?"
ls -l "$R"/5_2_route.odb "$R"/6_final.v "$R"/6_final.spef 2>/dev/null
python3 - "$FLOW/logs/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0/5_2_route.json" <<'PY'
import json,sys
try:
    d=json.load(open(sys.argv[1])); print('drc', d.get('detailedroute__route__drc_errors'))
except Exception as e:
    print('no route json', e)
PY
