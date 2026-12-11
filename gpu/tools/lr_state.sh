#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls -l "$R" 2>/dev/null | tail -8
echo === log
tail -3 "$L/5_2_route.tmp.log" 2>/dev/null
ls -l "$L/5_2_route.json" 2>/dev/null
echo === block dir
ls -l /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR 2>/dev/null
date +%H:%M
