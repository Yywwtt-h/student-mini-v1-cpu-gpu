#!/bin/bash
for q in q0_LL q1_LR; do
  echo "==== $q"
  L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-$q/5_2_route.tmp.log 2>/dev/null | head -1)
  n=$(awk '/Viol\/Layer/{last=NR} END{print last}' "$L")
  sed -n "${n},$((n+5))p" "$L"
done
