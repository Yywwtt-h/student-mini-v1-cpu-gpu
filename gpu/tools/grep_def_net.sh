#!/bin/bash
D=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.def
ls -l "$D"
echo "== count of macro_rdata net defs"
grep -c 'macro_rdata' "$D"
echo "== first net line with g_data_slice[0] and macro_rdata[0]"
grep -n 'macro_rdata\\\[0\\\]' "$D" | head -3
echo "== show one net block (slice0 rdata[0])"
n=$(grep -n 'g_data_slice\\\[0\\\].*macro_rdata\\\[0\\\]' "$D" | head -1 | cut -d: -f1)
echo "line $n"
if [ -n "$n" ]; then sed -n "${n},$((n+12))p" "$D"; fi
echo "== met2 ROUTED lines near slice5 region?"
true
