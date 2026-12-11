#!/bin/bash
for n in vortex_dp_80x64_w4 vortex_sp_32x256_w1 vortex_sp_32x512_w4 vortex_sp_32x1024_w4 vortex_sp_64x128_w8 vortex_sp_128x128_w16; do
  P=/home/ywt/gpu-resignoff/openram/out/$n/$n.lef
  B=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/$n/$n.lef
  echo "== $n"
  [ -f "$P" ] && { echo "pristine $(stat -c %s "$P") tab=$(grep -c PIN_TAB_PROMOTED "$P")"; grep -m1 SIZE "$P"; } || echo "MISSING pristine"
  [ -f "$B" ] && echo "banked $(stat -c %s "$B") tab=$(grep -c PIN_TAB_PROMOTED "$B")"
done
