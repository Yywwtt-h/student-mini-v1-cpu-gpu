#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/vortex_physical_top_q1.lef
echo "== head"
sed -n '1,22p' "$L"
echo "== around 54824"
sed -n '54815,54830p' "$L"
echo "== around 54992"
sed -n '54980,54996p' "$L"
echo "== around 55172"
sed -n '55160,55176p' "$L"
echo "== OBS marker line"
grep -n '^  OBS' "$L"
