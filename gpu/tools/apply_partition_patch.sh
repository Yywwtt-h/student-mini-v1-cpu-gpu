#!/bin/bash
pkill -TERM -f gpu_quadrant_partition.tcl 2>/dev/null
pkill -TERM -f gpu_partition_stage.py 2>/dev/null
sleep 3
ps -ef | grep -E 'quadrant_partition|gpu_partition_stage' | grep -v grep | head -3
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_partition_tcl.py
grep -n 'fconfigure stdout\|net_fanout\|ft_passes' /home/ywt/gpu-resignoff/sources/integration/student-mini/gpu_quadrant_partition.tcl | head
