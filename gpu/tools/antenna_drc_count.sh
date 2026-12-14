#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
ls -l "$W" | tail -8
echo === antenna1 drc count
if [ -f "$W/antenna1.drc" ]; then
  grep -c '^violation type' "$W/antenna1.drc" 2>/dev/null || true
  grep -c 'VIOLATED' "$W/antenna1.drc" 2>/dev/null || true
  head -3 "$W/antenna1.drc"
fi
echo === 5_2 db
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_2_route.odb
date +%H:%M
