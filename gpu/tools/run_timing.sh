#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/prepare_timing.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
B=$(ls -d build/student-mini/gpu-macro-boundary/*/ | head -1)
python3 scripts/prepare_student_mini_gpu_timing_boundary.py --boundary "$B"
echo "PREPARE_TIMING_DONE $(date -Is)"
