#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/run_one.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
W=build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26
python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$W" --shards 1 --shard 0 --ordinals 0
echo "RUN_ONE_DONE $(date -Is)"
