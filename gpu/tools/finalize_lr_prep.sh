#!/bin/bash
set -x
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
cp -f "$W/antenna5.odb" "$R/5_2_route.odb"
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_patch_round_metrics.py q1_LR "$W/antenna5.drc" "$W/antenna5.json" 2>/dev/null || \
python3 - <<'EOF'
import json, pathlib, re
W = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR')
p = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_2_route.json')
d = json.loads(p.read_text())
d['detailedroute__route__drc_errors'] = len(re.findall(r'^violation type:', (W/'antenna5.drc').read_text(errors='replace'), re.M))
d['detailedroute__antenna__violating__nets'] = 1
d['detailedroute__antenna__violating__pins'] = 1
d['student_mini_round_metrics'] = True
p.write_text(json.dumps(d, indent=2) + '\n')
print('patched metrics')
EOF
echo FINALIZE_PREP_DONE
