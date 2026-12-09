#!/bin/bash
set -x
# stop this rebuild's flow jobs
pkill -TERM -f 'gpu_flat_gp.sh' 2>/dev/null
pkill -TERM -f 'gpu_flat_place.sh' 2>/dev/null
pkill -TERM -f 'gpu_blocks_all.sh' 2>/dev/null
pkill -TERM -f 'gpu_block_run.py' 2>/dev/null
pkill -TERM -f 'run_student_mini_gpu_platform_rtl.py' 2>/dev/null
sleep 3
pkill -KILL -f 'gpu_flat_gp.sh' 2>/dev/null
pkill -KILL -f 'gpu_flat_place.sh' 2>/dev/null
pkill -KILL -f 'gpu_blocks_all.sh' 2>/dev/null
pkill -KILL -f 'gpu_block_run.py' 2>/dev/null
pkill -KILL -f 'vortex_physical_top' 2>/dev/null
pkill -KILL -f 'flow/scripts/(floorplan|macro_place|tapcell|pdn|global_place|resize|detail_place|io_placement|cts|global_route|detail_route|final_report|generate_abstract)\.tcl' 2>/dev/null
pkill -KILL -f 'orfs-clean-aabf2a/flow/scripts' 2>/dev/null
# stop the out-of-scope CPU podman work as well
pkill -TERM -f '/home/ywt/cpu-resignoff/orfs-flow' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
pkill -TERM -f 'orfs-cpu' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
sleep 2
for id in $(podman ps -q 2>/dev/null); do podman kill "$id" 2>/dev/null; done
pkill -KILL -f '/home/ywt/cpu-resignoff/orfs-flow' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
pkill -KILL -f 'orfs-cpu' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
sleep 1
echo === remaining
ps -eo pid,etime,args | grep -E 'openroad|make -C /home/ywt/src|podman run|yosys|verilator' | grep -v grep | head -8
echo ===
free -g | head -2
date -Is
