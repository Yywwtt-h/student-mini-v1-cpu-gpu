#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/prepare_physical.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
B=$(ls -d build/student-mini/gpu-boundary/*/ | head -1)
python3 scripts/prepare_student_mini_gpu_physical.py --boundary "$B"
echo "PREPARE_PHYSICAL_DONE $(date -Is)"
