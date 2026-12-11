#!/bin/bash
L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-q1_LR/5_2_route.tmp.log 2>/dev/null | head -1)
grep -nE 'Viol/Layer|Metal Spacing|Short|Number of violations' "$L" | tail -8
echo === last table context
awk '/Viol\/Layer/{last=NR} END{print last}' "$L" | while read n; do sed -n "${n},$((n+8))p" "$L"; done
