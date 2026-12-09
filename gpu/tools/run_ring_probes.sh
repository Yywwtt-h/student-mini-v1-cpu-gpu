#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram_ring_probe.log 2>&1
set -x
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/make_ring_probes.py >/dev/null
cd /home/ywt/src/OpenRAM-1.2.50
export OPENRAM_HOME=/home/ywt/src/OpenRAM-1.2.50/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM-1.2.50/technology
export PYTHONPATH=$OPENRAM_HOME
export PDK_ROOT=/home/ywt/pdk/share/pdk
for n in probe_ring_32x256 probe_ring_perim_32x256; do
  rm -rf /home/ywt/gpu-resignoff/openram/$n
  mkdir -p /home/ywt/gpu-resignoff/openram/$n
  echo "=== $n"
  timeout 900 python3 sram_compiler.py -t sky130 -p /home/ywt/gpu-resignoff/openram/$n \
    /home/ywt/gpu-resignoff/openram/configs/$n.py
  echo "${n}_EXIT=$?"
  ls /home/ywt/gpu-resignoff/openram/$n
done
echo RING_PROBE_DONE
