#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
R=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
export SKIP_ANTENNA_REPAIR_POST_DRT=1
export STUDENT_MINI_BLOCK_DRT_BATCH=32
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-block-q0_LL NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_2_route finish do-generate_abstract
echo "DRT_EXIT=$?"
python3 - "$FLOW/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print('drc', d.get('detailedroute__route__drc_errors'), 'ant', d.get('detailedroute__antenna__violating__nets'))
PY
ls -l "$R"/5_2_route.odb "$R"/6_final.odb "$R"/vortex_physical_top_q0.lef 2>/dev/null
