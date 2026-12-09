#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/run_fault_tail.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
W=build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73
python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$W" --shards 1 --shard 0 --ordinals 972 973 975 976 977 978 979 980 981 982 983 984 985 986 987 988 989 990 991 992 993 994 995 996 997 998 999
echo "RUN_FAULT_TAIL_DONE $(date -Is)"
