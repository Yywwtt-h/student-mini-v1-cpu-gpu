#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/run_1000.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
W=build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26
F=$(ls -dt build/student-mini/gpu/*/ | head -1)
for s in 0 1 2 3; do
  python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$W" --shards 4 --shard "$s" > "/home/ywt/gpu-resignoff/logs/run_shard$s.log" 2>&1 &
done
wait
echo "RUN_SHARDS_DONE $(date -Is)"
python3 scripts/run_student_mini_gpu_platform_rtl.py assemble --work "$W" --vectors data/golden/vectors.jsonl --functional-results "$F"
echo "ASSEMBLE_DONE $(date -Is)"
