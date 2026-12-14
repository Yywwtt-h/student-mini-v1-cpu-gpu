#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
P=$FLOW/reports/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL
L=$FLOW/logs/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL
echo "== drc"
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print('drc', d.get('detailedroute__route__drc_errors'), 'ant', d.get('detailedroute__antenna__violating__nets'))
PY
echo "== report"
sed -n '1,12p' "$P/5_route_drc.rpt" 2>/dev/null
