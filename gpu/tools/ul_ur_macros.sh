#!/bin/bash
B=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1
for k in q2_UL q3_UR; do
  echo "== $k"
  grep -oE 'location \{[0-9.]+ [0-9.]+\}' "$B/$k/macro-placement.tcl" | head -12
  echo "count: $(grep -c place_macro "$B/$k/macro-placement.tcl")"
done
