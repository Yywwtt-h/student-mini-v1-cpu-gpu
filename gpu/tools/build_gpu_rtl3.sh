#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_rtl_build3.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
B=build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
F=build/student-mini/gpu/7927c11e13e4717f160cfb1164f6600085e9be8dd1f4bd1eff9d5167d02359f3
python3 scripts/run_student_mini_gpu_platform_rtl.py build --boundary "$B" --functional "$F"
echo "GPU_RTL_BUILD3_DONE $(date -Is)"
