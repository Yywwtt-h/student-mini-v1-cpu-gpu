#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls "$L" | head -20
echo ===
for f in "$L"/*.rpt "$L"/6_report.log "$L"/6_report.json; do
  [ -f "$f" ] && echo "FILE $f"
done
grep -Rl 'Startpoint' "$L" 2>/dev/null | head -3
