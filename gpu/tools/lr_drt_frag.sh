#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
export SKIP_ANTENNA_REPAIR_POST_DRT=1
export STUDENT_MINI_BLOCK_DRT_BATCH=32
rm -f "$R"/5_2_route.odb "$R"/5_3_fillcell.odb "$R"/5_route.odb "$R"/5_route.sdc
rm -f "$R"/6_1_fill.odb "$R"/6_1_fill.sdc "$R"/6_final.odb "$R"/6_final.def "$R"/6_final.sdc "$R"/6_final.spef "$R"/6_final.v
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-block-q1_LR NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_2_route finish do-generate_abstract
echo "DRT_EXIT=$?"
python3 - "$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for k in sorted(d):
    if 'drc' in k and 'iter' not in k or 'antenna__violating' in k:
        print(k,'=',d[k])
PY
ls -l "$R"/5_2_route.odb "$R"/6_final.odb "$R"/vortex_physical_top_q1.lef 2>/dev/null
