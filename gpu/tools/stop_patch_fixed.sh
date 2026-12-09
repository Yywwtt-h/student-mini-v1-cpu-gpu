#!/bin/bash
set -x
pkill -TERM -f 'gpu_block_run.py' 2>/dev/null
pkill -TERM -f 'student-mini-gpu-block' 2>/dev/null
sleep 3
pkill -KILL -f 'gpu_block_run.py' 2>/dev/null
pkill -KILL -f 'student-mini-gpu-block' 2>/dev/null
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_fixed_budget.py
python3 - <<'EOF'
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_prepare_blocks.sh')
s = p.read_text()
s = s.replace("  --flat-budgets 2.7 \\\n", "  --flat-budgets 2.7 \\\n  --fixed-budget 2.7 \\\n")
p.write_text(s)
print('prepare script uses --fixed-budget 2.7')
EOF
grep -n 'fixed-budget' /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_prepare_blocks.sh
