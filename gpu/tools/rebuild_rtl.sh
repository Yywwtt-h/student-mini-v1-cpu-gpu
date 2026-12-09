#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_rtl_build4.log 2>&1
set -x
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_hipcc2.py
cd /home/ywt/gpu-resignoff/sources
python3 scripts/prepare_student_mini_gpu.py --input-dir build/student-mini/input-images/32e74b59856919a902622148505d6a3ed35c675224b550139181b5824fb1b921
F=$(ls -dt build/student-mini/gpu/*/ | head -1)
B=build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
python3 scripts/run_student_mini_gpu_platform_rtl.py build --boundary "$B" --functional "$F"
echo "GPU_RTL_BUILD4_DONE $(date -Is)"
