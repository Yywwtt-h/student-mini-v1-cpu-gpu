#!/bin/bash
D=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition
for d in "$D"/*/; do
  echo "== $d"
  grep -E 'PARTITION_INSTANCES|REFINE|FEEDTHROUGH|REFINED' "$d/partition.log" 2>/dev/null | tail -8
  ls -l "$d" | tail -5
done
