#!/bin/bash
L=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
grep -n 'PIN \|DIRECTION\|USE ' "$L" | head -20
echo === count pins
grep -c '^  PIN ' "$L"
grep -n 'vccd1\|vssd1\|VPWR\|VGND\|VDD\|VSS' "$L" | head
echo === lib
grep -n 'pg_pin\|vccd1\|vssd1' /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8_TT_1p8V_25C.lib | head -6
