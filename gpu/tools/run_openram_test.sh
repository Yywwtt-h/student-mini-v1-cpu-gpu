#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram_sp32x256.log 2>&1
set -x
mkdir -p /home/ywt/gpu-resignoff/openram/out/sp_32x256_w1
export PDK_ROOT=/home/ywt/pdk/share/pdk
export OPENRAM_HOME=/home/ywt/src/OpenRAM/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM/technology
export PYTHONPATH=/home/ywt/src
cd /home/ywt/src
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/run_openram.py /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/cfg_sp_32x256_w1.py
echo "OPENRAM_TEST_DONE $(date -Is)"
