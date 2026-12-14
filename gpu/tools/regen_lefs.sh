#!/bin/bash
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/promote_macro_pins_spread.py
echo "== din0[0] after rewrite"
L=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
sed -n '/PIN din0\[0\]/,/END din0\[0\]/p' "$L"
echo "== layer counts"
for l in met1 met2 met3 met4; do printf "%-5s %s\n" "$l" "$(grep -c "LAYER  *$l ;" "$L")"; done
echo "== OBS layers"
awk '/OBS/{f=1} f && /LAYER/{print NR": "$0}' "$L" | head
