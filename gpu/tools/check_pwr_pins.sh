#!/bin/bash
for d in /home/ywt/gpu-resignoff/openram/out1250/sweep_* /home/ywt/gpu-resignoff/openram/out1250/sp_32x256_w1 /home/ywt/gpu-resignoff/openram/out/*/; do
  lef=$(ls "$d"/*.lef 2>/dev/null | head -1)
  [ -z "$lef" ] && continue
  n=$(sed -n '/PIN vccd1/,/END vccd1/p' "$lef" | grep -c 'RECT\|LAYER')
  echo "$n $(basename "$d")"
done | sort -rn | head -12
