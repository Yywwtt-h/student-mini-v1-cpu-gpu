#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
for k in q0_LL q1_LR q2_UL q3_UR; do
  case $k in
    q0_LL) d=vortex_physical_top_q0;;
    q1_LR) d=vortex_physical_top_q1;;
    q2_UL) d=vortex_physical_top_q2;;
    q3_UR) d=vortex_physical_top_q3;;
  esac
  R=$FLOW/results/sky130hd/$d/student-mini-gpu-block-$k
  echo "== $k"
  ls -l --time-style=+%m-%d_%H:%M "$R"/{1_floorplan,2_floorplan,3_place,4_cts,4_1_cts,5_1_grt,5_2_route,6_final}.odb 2>/dev/null | awk '{print $6, $7, $5, $8}'
done
echo "== LL live"
L=$FLOW/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL/5_2_route.tmp.log
tail -2 "$L" 2>/dev/null
ps -eo pid,etime,pcpu,rss,args | grep q0_LL | grep -v grep | grep openroad | head -1
free -g | head -2
date +%m-%d_%H:%M
