#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gen_macros.log 2>&1
set -x
cd /home/ywt/src/OpenRAM-1.2.50
source setpaths.sh
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gen_macro_configs.py
for n in vortex_sp_32x256_w1 vortex_sp_32x512_w4 vortex_sp_32x1024_w4 vortex_sp_64x128_w8 vortex_sp_128x128_w16 vortex_dp_80x64_w4; do
  echo "=== $n $(date -Is)"
  if ls /home/ywt/gpu-resignoff/openram/out/$n/*.lef >/dev/null 2>&1; then echo "SKIP $n"; continue; fi
  python3 sram_compiler.py /home/ywt/gpu-resignoff/openram/configs/$n.py
done
echo "GEN_MACROS_DONE $(date -Is)"
