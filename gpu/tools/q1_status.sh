#!/bin/bash
q=q1_LR
L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-$q/5_2_route.tmp.log 2>/dev/null | head -1)
grep -E 'Number of violations|stubborn|Start [0-9]+(st|nd|rd|th) optimization' "$L" 2>/dev/null | tail -10
echo === procs
ps -eo pid,etime,pcpu,rss,args | grep 'student-mini-gpu-block-q1_LR' | grep -v grep | head -5
free -g | head -2
ls -l /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR/completion.json 2>/dev/null
date +%H:%M
