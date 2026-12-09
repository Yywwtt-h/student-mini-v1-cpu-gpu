#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram1250_probe_perim.log 2>&1
set -x
mkdir -p /home/ywt/gpu-resignoff/openram/out1250/probe_perim_32x256_w8
cd /home/ywt/src/OpenRAM-1.2.50
source setpaths.sh
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 sram_compiler.py /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/cfg1250_probe_perim.py
echo "OPENRAM1250_PERIM_DONE $(date -Is)"
