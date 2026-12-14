#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
L=$FLOW/logs/sky130hd/vortex_physical_top_q3/student-mini-gpu-block-q3_UR
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print('drc', d.get('detailedroute__route__drc_errors'), 'ant', d.get('detailedroute__antenna__violating__nets'))
PY
