#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram_supply_probe.log 2>&1
set -x
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/openram_supply_probe.py
rm -rf /home/ywt/gpu-resignoff/openram/probe_supply
mkdir -p /home/ywt/gpu-resignoff/openram/probe_supply
cd /home/ywt/src/OpenRAM-1.2.50
export OPENRAM_HOME=/home/ywt/src/OpenRAM-1.2.50/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM-1.2.50/technology
export PYTHONPATH=$OPENRAM_HOME
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 sram_compiler.py -t sky130 -p /home/ywt/gpu-resignoff/openram/probe_supply \
  /home/ywt/gpu-resignoff/openram/configs/probe_supply_32x256.py
echo "PROBE_EXIT=$?"
ls /home/ywt/gpu-resignoff/openram/probe_supply
