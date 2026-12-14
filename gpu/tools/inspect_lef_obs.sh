#!/bin/bash
L=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
echo "== size"; wc -l "$L"
echo "== header"; sed -n '1,12p' "$L"
echo "== OBS layers"; grep -n 'OBS\|LAYER met\|LAYER li\|LAYER mcon\|LAYER via' "$L" | sed -n '1,80p'
echo "== tail"; tail -30 "$L"
