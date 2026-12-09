#!/bin/bash
for d in /home/ywt/gpu-resignoff/openram/out/vortex_*; do
  n=$(basename "$d")
  printf "%-28s lef=%s gds=%s v=%s lib=%s\n" "$n" \
    "$(ls "$d"/*.lef 2>/dev/null | wc -l)" \
    "$(ls "$d"/*.gds 2>/dev/null | wc -l)" \
    "$(ls "$d"/*.v 2>/dev/null | wc -l)" \
    "$(ls "$d"/*_TT_1p8V_25C.lib 2>/dev/null | wc -l)"
done
echo ---
ls -lh /home/ywt/gpu-resignoff/openram/out/vortex_sp_32x256_w1 | head
