#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_rtl_build2.log 2>&1
set -x
cp /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/assemble_student_mini_gpu_counters.py /home/ywt/gpu-resignoff/sources/scripts/assemble_student_mini_gpu_counters.py
cd /home/ywt/gpu-resignoff/sources
B=build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
F=$(ls -d build/student-mini/gpu/*/ | head -1)
python3 scripts/run_student_mini_gpu_platform_rtl.py build --boundary "$B" --functional "$F"
echo "GPU_RTL_BUILD2_DONE $(date -Is)"
