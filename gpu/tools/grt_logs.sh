#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
echo "== logs"
ls -l "$L" | head -40
echo "== GRT macro/blockage counts"
grep -rhE 'Macros:|Blockages:|GRT-000[1-4]|blocked' "$L" 2>/dev/null | head -20
echo "== grt log tail"
for f in "$L"/*grt*.log "$L"/5_1_grt*; do
  [ -f "$f" ] || continue
  echo "-- $f"; grep -E 'Macros:|Blockages:' "$f" | head -3
done
