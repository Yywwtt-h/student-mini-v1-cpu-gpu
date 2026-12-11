#!/bin/bash
q=q1_LR
R=$(ls -d /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/*/student-mini-gpu-block-$q 2>/dev/null | head -1)
L=$(ls -d /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-$q 2>/dev/null | head -1)
echo "R=$R"
ls -l "$R" | tail -8
echo === 5_2 route json
python3 - "$L/5_2_route.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
for k in sorted(d):
    if any(t in k for t in ('drc', 'antenna', 'timing__setup__ws', 'timing__hold__ws', 'power__total', 'instance__count')):
        print(k, '=', d[k])
EOF
echo === 6_report
python3 - "$L/6_report.json" <<'EOF'
import json, sys, re
t = open(sys.argv[1]).read()
for k in ('finish__timing__setup__ws', 'finish__timing__hold__ws'):
    v = re.findall(r'"' + k + r'"\s*:\s*([-+0-9.eE]+|null)', t)
    print(k, '=', v[-1] if v else None)
EOF
ls -l "$R"/*.lef "$R"/*.lib 2>/dev/null
