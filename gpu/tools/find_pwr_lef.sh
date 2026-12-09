#!/bin/bash
find /home/ywt/gpu-resignoff/sources/build /home/ywt/gpu-resignoff/package/sources/build -name '*.lef' 2>/dev/null | head -10
echo ===
for f in $(find /home/ywt/gpu-resignoff/sources/build /home/ywt/gpu-resignoff/package/sources/build -name '*.lef' 2>/dev/null | head -12); do
  n=$(sed -n '/PIN vccd1/,/END vccd1/p' "$f" | grep -c 'RECT')
  n2=$(sed -n '/PIN VDD/,/END VDD/p' "$f" | grep -c 'RECT')
  echo "$n vccd1_rects / $n2 VDD_rects  $f"
done
