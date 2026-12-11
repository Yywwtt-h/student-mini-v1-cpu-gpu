#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
for f in 3_4_place_resized.log 4_1_cts.log 5_1_grt.log; do
  echo "==== $f"
  grep -nE 'delaybuf|useful|skew|insertion' "$L/$f" 2>/dev/null | head -10
done
echo "==== names of delaybuf instances (db or netlist)"
grep -c 'delaybuf_' /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.v 2>/dev/null
grep -o 'delaybuf_[0-9]*_core_clock' /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.v 2>/dev/null | sort -u | head -5
