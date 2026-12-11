#!/bin/bash
for q in q0_LL q1_LR; do
  echo "==== $q"
  L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-$q/5_2_route.tmp.log 2>/dev/null | head -1)
  grep -E 'Number of violations|Start [0-9]+(st|nd|rd|th) optimization' "$L" 2>/dev/null | tail -8
done
