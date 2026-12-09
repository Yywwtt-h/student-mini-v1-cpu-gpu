#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/run_1000_fault.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
W=build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73
for s in 0 1 2 3; do
  python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$W" --shards 4 --shard "$s" > "/home/ywt/gpu-resignoff/logs/runf_shard$s.log" 2>&1 &
done
wait
echo "RUN_FAULT_SHARDS_DONE $(date -Is)"
