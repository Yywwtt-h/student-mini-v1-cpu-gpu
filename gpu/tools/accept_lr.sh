#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
echo "== route drc/antenna"
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print('drc', d.get('detailedroute__route__drc_errors'))
PY
echo "== PSM"
grep -E 'PSM-0040|All shapes|Percentage drop' "$L/6_report.log" | tail -6
echo "== abstract"
ls -l "$R"/vortex_physical_top_q1.lef "$R"/vortex_physical_top_q1_typ.lib "$R"/6_final.v "$R"/6_final.spef
echo "== accept"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_accept_block.py q1_LR --allow-known-gaps
cat /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR/accept.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('status',d['status'],'drc',d['route_metrics']['drc'],'ant',d['route_metrics']['antenna_nets'],'override',d.get('signoff_gate_override'))"
