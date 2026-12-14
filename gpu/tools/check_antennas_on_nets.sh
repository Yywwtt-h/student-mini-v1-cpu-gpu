#!/bin/bash
D=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.def
for pat in 'macro_rdata\\\[0\\\]' 'macro_rdata\\\[3\\\]' 'macro_rdata\\\[8\\\]' 'macro_rdata\\\[11\\\]' 'macro_rdata\\\[14\\\]' 'macro_rdata\\\[38\\\]' 'net69464 '; do
  echo "-- $pat"
  grep -m1 "g_data_slice.0.*${pat}" "$D" | grep -o 'ANTENNA_[0-9]* DIODE' | sort -u | tr '\n' ' '
  echo
done
echo "== total antenna diodes in DEF"
grep -c 'ANTENNA_.* DIODE' "$D"
