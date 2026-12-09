#!/bin/bash
set -x
pkill -TERM -f 'gpu_block_run.py' 2>/dev/null
pkill -TERM -f 'student-mini-gpu-block' 2>/dev/null
sleep 4
pkill -KILL -f 'gpu_block_run.py' 2>/dev/null
pkill -KILL -f 'student-mini-gpu-block' 2>/dev/null
pkill -KILL -f 'detail_route.tcl' 2>/dev/null
pkill -KILL -f 'global_route.tcl' 2>/dev/null
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
rm -rf "$FLOW"/results/sky130hd/vortex_physical_top_q* "$FLOW"/logs/sky130hd/vortex_physical_top_q* "$FLOW"/reports/sky130hd/vortex_physical_top_q*
rm -rf /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical
rm -f "$FLOW"/results/sky130hd/vortex_physical_top/gpu-flat-fault/{2_*.odb,3_*.odb,2_*.sdc,3_*.sdc,2_*.v,3_*.v}
ls "$FLOW"/results/sky130hd/vortex_physical_top/gpu-flat-fault/ | head
free -g | head -2
df -h / | tail -1
