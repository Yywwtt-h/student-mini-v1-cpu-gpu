#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/run_fault_one.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
W=build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73
python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$W" --shards 1 --shard 0 --ordinals 290
python3 - <<'EOF'
import json
p='/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/runs/0290-c0/record.json'
d=json.load(open(p))
print({k:d.get(k) for k in ('complete','device_fault','instructions','cycles','output')})
EOF
echo "RUN_FAULT_ONE_DONE $(date -Is)"
