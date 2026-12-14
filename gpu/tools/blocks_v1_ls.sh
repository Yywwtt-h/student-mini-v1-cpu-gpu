#!/bin/bash
B=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1
ls "$B"
echo "---"
for d in "$B"/q*; do
  echo "== $(basename "$d")"
  ls "$d"
done
echo "=== summary head"
head -40 "$B"/summary.json 2>/dev/null
