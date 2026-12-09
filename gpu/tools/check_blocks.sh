#!/bin/bash
for b in LL LR; do
  echo "===== $b"
  L=/home/ywt/gpu-resignoff/logs/block_$b.log
  tail -4 "$L" 2>/dev/null
  grep -E 'Error|ERROR|HOLD|STAGE|make\[' "$L" 2>/dev/null | tail -3
done
echo === stages
for q in q0_LL q1_LR; do
  echo "-- $q"
  ls /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q*/student-mini-gpu-block-$q/ 2>/dev/null | tail -4
done
echo === disk
df -h / | tail -1
free -g | head -2
date +%H:%M
