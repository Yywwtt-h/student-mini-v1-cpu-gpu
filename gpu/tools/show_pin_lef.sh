#!/bin/bash
L=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
sed -n '10,32p' "$L"
echo ===DOUT
grep -n 'PIN dout0\[0\]' -A7 "$L" | head -9
echo ===SIZE
grep -m1 'SIZE' "$L"
