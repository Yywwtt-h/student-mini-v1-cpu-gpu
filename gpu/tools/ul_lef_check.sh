#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL/vortex_physical_top_q2.lef
echo "== layers"
for l in met1 met2 met3 met4 met5; do printf "%-5s %s\n" "$l" "$(grep -c "LAYER  *$l ;" "$L")"; done
echo "== OBS met5 rect (indent 4/5)"
grep -n -A1 '^    LAYER met5 ;' "$L" | head -4
echo "== pin count"
grep -c '^  PIN ' "$L"
echo "== OBS marker"
grep -n '^  OBS' "$L"
