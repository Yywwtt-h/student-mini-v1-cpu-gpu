#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
P=$FLOW/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/lr-9000-base-drc5
mkdir -p "$OUT"
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for k in sorted(d):
    if 'drc' in k or 'antenna' in k:
        print(k,'=',d[k])
PY
cp -f "$P/5_route_drc.rpt" "$OUT/" 2>/dev/null
cp -f "$R/5_2_route.odb" "$OUT/" 2>/dev/null
cp -f "$L/5_2_route.json" "$OUT/" 2>/dev/null
cp -f "$R/6_final.v" "$R/6_final.spef" "$R/6_final.sdc" "$OUT/" 2>/dev/null
cp -f "$R/vortex_physical_top_q1.lef" "$R/vortex_physical_top_q1_typ.lib" "$OUT/" 2>/dev/null
echo "== drc report"
sed -n '1,24p' "$P/5_route_drc.rpt" 2>/dev/null
echo SAVED
