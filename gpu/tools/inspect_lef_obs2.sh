#!/bin/bash
L=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
echo "== layer counts"
for l in li1 met1 met2 met3 met4 met5; do
  printf "%-5s %s\n" "$l" "$(grep -c "LAYER  *$l ;" "$L")"
done
echo "== OBS section start"
grep -n 'OBS' "$L"
echo "== layers after OBS"
awk '/OBS/{f=1} f && /LAYER/{print NR": "$0}' "$L" | head -40
echo "== any met2 rects"
grep -n -A2 'LAYER  *met2 ;' "$L" | head -20
