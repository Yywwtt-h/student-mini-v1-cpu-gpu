#!/bin/bash
mkdir -p /home/ywt/cpu-resignoff/logs /home/ywt/cpu-resignoff/openram/out1250
exec > /home/ywt/cpu-resignoff/logs/openram1250_probe_1w_a2opts.log 2>&1
set -x
mkdir -p /home/ywt/cpu-resignoff/openram/out1250/probe_1w1r_a2opts_32x1024
cd /home/ywt/src/OpenRAM-1.2.50
source setpaths.sh
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 sram_compiler.py /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/cpu/tools/cfg1250_probe_1w_a2opts.py
echo "OPENRAM1250_1W_A2OPTS_DONE $(date -Is)"
