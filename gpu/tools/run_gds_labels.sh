#!/bin/bash
cd /home/ywt/src/OpenRAM-1.2.50
export OPENRAM_HOME=/home/ywt/src/OpenRAM-1.2.50/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM-1.2.50/technology
export PYTHONPATH=$OPENRAM_HOME
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gds_pin_labels.py \
  /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.gds \
  /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.py 2>&1 | tail -12
