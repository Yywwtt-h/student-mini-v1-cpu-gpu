#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== files"
ls -l --time-style=+%m-%d_%H:%M "$R"/*.odb 2>/dev/null | awk '{print $6,$7,$5,$8}'
echo "== stage logs"
for f in 5_1_grt.tmp.log 5_2_route.tmp.log; do
  [ -f "$L/$f" ] && { echo "-- $f"; tail -3 "$L/$f"; }
done
echo "== driver"
ps -eo pid,etime,pcpu,rss,args | grep q1_LR | grep -v grep | head -3
free -g | head -2
date +%m-%d_%H:%M
