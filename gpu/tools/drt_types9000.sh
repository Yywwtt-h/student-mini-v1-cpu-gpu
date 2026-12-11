#!/bin/bash
for q in q0_LL q1_LR; do
  echo "==== $q"
  L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_${q:1:1}/student-mini-gpu-block-$q/5_2_route.tmp.log
  [ -f "$L" ] || L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-$q/5_2_route.tmp.log 2>/dev/null | head -1)
  grep -nE 'Number of violations|Start [0-9]+(st|nd|rd|th) optimization|Cut Spacing|Metal Spacing|Short|Min Area|Pin Access' "$L" 2>/dev/null | tail -12
done
