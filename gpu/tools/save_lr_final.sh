#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/lr-9000-final
mkdir -p "$OUT"
cp -f "$R/6_final.v" "$R/6_final.spef" "$R/6_final.sdc" "$OUT/" 2>/dev/null
cp -f "$R/vortex_physical_top_q1.lef" "$R/vortex_physical_top_q1_typ.lib" "$OUT/" 2>/dev/null
cp -f "$L/5_2_route.json" "$L/6_report.json" "$OUT/" 2>/dev/null
cp -f "$R/5_2_route.odb" "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR/accept.json "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR/antenna.json "$OUT/" 2>/dev/null
python3 - "$L/6_report.json" "$L/5_2_route.json" <<'PY'
import json,sys
f=json.load(open(sys.argv[1])); r=json.load(open(sys.argv[2]))
for k in ('finish__timing__setup__ws','finish__timing__hold__ws','finish__timing__setup__tns','finish__timing__hold__tns',
          'finish__design__instance__area','finish__power__total'):
    print(k,'=',f.get(k))
print('drc =', r.get('detailedroute__route__drc_errors'))
PY
ls -l "$OUT"
