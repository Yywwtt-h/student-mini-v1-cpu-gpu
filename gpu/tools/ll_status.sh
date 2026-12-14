#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
echo "== completion"; ls -l "$W/completion.json" 2>/dev/null
echo "== make tail"; tail -2 "$W/make.log" 2>/dev/null
echo "== drt counts"; grep -E 'Number of violations' "$L/5_2_route.tmp.log" 2>/dev/null | tail -3
echo "== stage files"; ls -l "$R" 2>/dev/null | tail -4
echo "== procs"; ps -eo pid,etime,pcpu,rss,args | grep 'student-mini-gpu-block-q0_LL' | grep -v grep | head -2
free -g | head -2
date +%H:%M
