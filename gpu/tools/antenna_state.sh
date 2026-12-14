#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
cat "$W/antenna.json" 2>/dev/null
echo === logs
for f in "$W"/antenna*.log; do
  [ -f "$f" ] || continue
  echo "-- $(basename "$f")"
  tail -2 "$f"
done
ls -l "$W"/antenna*.odb 2>/dev/null
date +%H:%M
