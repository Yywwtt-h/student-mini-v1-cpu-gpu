#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
python3 - "$L/5_2_route.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
for k in sorted(d):
    if any(t in k for t in ('drc', 'antenna')):
        print(k, '=', d[k])
EOF
echo === 6_report tail
tail -20 "$L/6_report.log" 2>/dev/null
echo === abstract
ls -l "$R"/*.lef "$R"/*_typ.lib 2>/dev/null
