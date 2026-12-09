#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_rtl_build.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
B=$(ls -d build/student-mini/gpu-timing-boundary/*/boundary | head -1)
F=$(ls -d build/student-mini/gpu/*/ | head -1)
python3 scripts/run_student_mini_gpu_platform_rtl.py build --boundary "$B" --functional "$F"
echo "GPU_RTL_BUILD_DONE $(date -Is)"
