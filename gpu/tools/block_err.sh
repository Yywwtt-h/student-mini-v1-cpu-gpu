#!/bin/bash
for q in q0_LL q1_LR; do
  echo "===== $q"
  L=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/$q/make.log
  grep -nE 'Error|ERROR|error:' "$L" | tail -5
  tail -25 "$L" | head -20
done
