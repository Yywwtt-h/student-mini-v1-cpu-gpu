#!/bin/bash
D=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.def
ls -l "$D"
echo "== net65541 occurrences"
grep -n 'net65541' "$D" | head -5
echo "== macro_rdata[11] occurrences"
grep -n 'macro_rdata\[11\]' "$D" | head -5
echo "== macro component placement"
grep -n 'g_vortex_sp_64x128_w8.u_macro' "$D" | head -3
