#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_fault_build.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
B=build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
F=build/student-mini/gpu-fault/02503bfb5fbabc8793e366cb220672b56a29da07a303202956a9ed833b2e5bcd
python3 scripts/run_student_mini_gpu_platform_rtl.py build --boundary "$B" --functional "$F"
echo "GPU_FAULT_BUILD_DONE $(date -Is)"
