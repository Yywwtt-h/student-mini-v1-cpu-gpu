#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
echo "== tmp log"
ls -l --time-style=+%m-%d_%H:%M:%S "$L"/5_2_route.tmp.log 2>/dev/null
tail -4 "$L"/5_2_route.tmp.log 2>/dev/null
echo "== openroad proc"
ps -eo pid,etime,time,pcpu,rss,comm,args | grep -E 'openroad|make' | grep -v grep | grep q0_LL | head -4
echo "== now"
date +%m-%d_%H:%M:%S
