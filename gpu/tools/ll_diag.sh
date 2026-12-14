#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
L=$FLOW/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
P=$FLOW/reports/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
echo "== stage mtimes"
ls -l --time-style=+%m-%d_%H:%M "$R"/*.odb 2>/dev/null | awk '{print $6,$7,$5,$8}'
echo "== drc progression"
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print('drc', d.get('detailedroute__route__drc_errors'), 'ant', d.get('detailedroute__antenna__violating__nets'))
items=[(int(k.split('iter:')[1]),v) for k,v in d.items() if '__iter:' in k]
for i,v in sorted(items)[-12:]:
    print(' iter',i,'=',v)
PY
echo "== drc types"
python3 - "$P/5_route_drc.rpt" <<'PY'
import re,sys,collections
t=open(sys.argv[1],errors='replace').read()
print('violations', len(re.findall(r'^violation type:', t, re.M)))
c=collections.Counter(re.findall(r'^violation type:\s*(\S+)', t, re.M))
print(dict(c))
for line in t.splitlines()[:12]:
    print(line[:200])
PY
