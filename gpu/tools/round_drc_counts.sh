#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
for n in 1 2 3; do
  f="$W/antenna$n.drc"
  if [ -f "$f" ]; then
    echo "round $n drc $(grep -c '^violation type' "$f")"
  else
    echo "round $n: no drc yet"
  fi
done
