#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
for f in "$W"/antenna5.ant "$W"/antenna5.ant.before "$W"/antenna4.ant "$W"/antenna3.ant; do
  [ -f "$f" ] && { echo "==== $(basename "$f")"; cat "$f"; }
done
