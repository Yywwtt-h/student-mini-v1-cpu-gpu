#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/vortex_physical_top_q1.lef
echo "== size"; ls -l "$L"
echo "== layer counts"
for l in met1 met2 met3 met4 met5; do printf "%-5s %s\n" "$l" "$(grep -c "LAYER  *$l ;" "$L")"; done
echo "== OBS met5 rects"
grep -n -A2 'LAYER  *met5 ;' "$L" | head -12
echo "== PIN count"
grep -c '^   PIN ' "$L"
