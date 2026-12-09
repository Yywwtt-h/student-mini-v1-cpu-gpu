#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram_master_probe.log 2>&1
set -x
rm -rf /home/ywt/gpu-resignoff/openram/probe_master_32x256
mkdir -p /home/ywt/gpu-resignoff/openram/probe_master_32x256
cd /home/ywt/src/OpenRAM
export OPENRAM_HOME=/home/ywt/src/OpenRAM/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM/technology
export PYTHONPATH=$OPENRAM_HOME
export PDK_ROOT=/home/ywt/pdk/share/pdk
python3 - <<'EOF'
import pathlib
root = pathlib.Path('/home/ywt/gpu-resignoff/openram')
head = '''word_size = 32
num_words = 256
write_size = 32
num_banks = 1
num_rw_ports = 0
num_r_ports = 1
num_w_ports = 1
local_array_size = 16
use_nix = False
tech_name = "sky130"
nominal_corner_only = True
route_supplies = True
perimeter_pins = False
check_lvsdrc = False
uniquify = True
output_name = "probe_master_32x256"
output_path = "{}"
'''
(root / 'configs/probe_master_32x256.py').write_text(head.format(root / 'probe_master_32x256/'))
EOF
timeout 1200 python3 sram_compiler.py -t sky130 -p /home/ywt/gpu-resignoff/openram/probe_master_32x256 \
  /home/ywt/gpu-resignoff/openram/configs/probe_master_32x256.py
echo "MASTER_EXIT=$?"
ls /home/ywt/gpu-resignoff/openram/probe_master_32x256
