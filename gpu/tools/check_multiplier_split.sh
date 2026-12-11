#!/bin/bash
B=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1
for q in q0_LL q1_LR q2_UL q3_UR; do
  echo "== $q"
  printf 'multiplier_pipe_reg_data_in ports: '
  grep -c 'multiplier_pipe_reg_data_in' "$B/$q/block.v" 2>/dev/null
  printf 'part__063927_ occurrences: '
  grep -c 'part__063927_' "$B/$q/block.v" 2>/dev/null
  printf 'muldiv_unit cells: '
  grep -c 'muldiv_unit' "$B/$q/block.v" 2>/dev/null
done
