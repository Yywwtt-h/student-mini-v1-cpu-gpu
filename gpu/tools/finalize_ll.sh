#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
R=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
L=$FLOW/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_block_finish.py q0_LL
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_accept_block.py q0_LL --allow-known-gaps
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/ll-9000-final
mkdir -p "$OUT"
cp -f "$R/6_final.v" "$R/6_final.spef" "$R/6_final.sdc" "$OUT/" 2>/dev/null
cp -f "$R/vortex_physical_top_q0.lef" "$R/vortex_physical_top_q0_typ.lib" "$OUT/" 2>/dev/null
cp -f "$L/5_2_route.json" "$L/6_report.json" "$W/accept.json" "$W/antenna.json" "$OUT/" 2>/dev/null
cp -f "$R/5_2_route.odb" "$OUT/" 2>/dev/null
python3 - "$L/6_report.json" "$L/5_2_route.json" <<'PY'
import json,sys
f=json.load(open(sys.argv[1])); r=json.load(open(sys.argv[2]))
print('drc', r.get('detailedroute__route__drc_errors'))
for k in ('finish__timing__setup__ws','finish__timing__hold__ws'):
    print(k,'=',f.get(k))
PY
