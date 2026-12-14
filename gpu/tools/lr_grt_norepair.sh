#!/bin/bash
# Save the DRC-7 LR result, then re-run global route with GRT antenna repair disabled
# (SKIP_ANTENNA_REPAIR=1) to test whether the through-macro routes come from repair_antennas.
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
P=$FLOW/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/lr-9000-drc7
mkdir -p "$OUT"
cp -f "$R/5_2_route.odb" "$OUT/" 2>/dev/null
cp -f "$R/6_final.v" "$R/6_final.spef" "$R/6_final.sdc" "$OUT/" 2>/dev/null
cp -f "$P/5_route_drc.rpt" "$OUT/" 2>/dev/null
cp -f "$L/5_2_route.json" "$OUT/" 2>/dev/null
cp -f "$R/vortex_physical_top_q1.lef" "$R/vortex_physical_top_q1_typ.lib" "$OUT/" 2>/dev/null
echo SAVED

rm -f "$R"/5_1_grt.odb "$R"/5_1_grt.sdc "$R"/5_2_route.odb "$R"/route.guide
rm -f "$R"/5_3_fillcell.odb "$R"/5_route.odb "$R"/5_route.sdc
rm -f "$R"/6_1_fill.odb "$R"/6_1_fill.sdc "$R"/6_final.odb "$R"/6_final.def "$R"/6_final.sdc "$R"/6_final.spef "$R"/6_final.v
rm -f "$L"/5_1_grt.json "$L"/5_2_route.json "$L"/6_report.json
export SKIP_ANTENNA_REPAIR=1
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-block-q1_LR NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_1_grt
echo "GRT_EXIT=$?"
ls -l "$R"/5_1_grt.odb "$R"/route.guide 2>/dev/null
