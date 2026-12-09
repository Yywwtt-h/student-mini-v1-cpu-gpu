#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/openram_wpr_sweep.log 2>&1
set -x
cd /home/ywt/src/OpenRAM-1.2.50
source setpaths.sh
export PDK_ROOT=/home/ywt/pdk/share/pdk
for wpr in 1 2 4 8; do
  d=/home/ywt/gpu-resignoff/openram/out1250/sweep_32x256_wpr$wpr
  rm -rf "$d"; mkdir -p "$d"
  cat > /home/ywt/gpu-resignoff/openram/configs/sweep_32x256_wpr$wpr.py <<EOF
word_size = 32
num_words = 256
write_size = 8
num_banks = 1
words_per_row = $wpr
num_rw_ports = 1
num_r_ports = 1
num_w_ports = 0
use_nix = False
tech_name = "sky130"
nominal_corner_only = True
route_supplies = "ring"
check_lvsdrc = False
uniquify = True
output_name = "sweep_32x256_wpr$wpr"
output_path = "$d/"
EOF
  echo "=== wpr=$wpr $(date -Is)"
  python3 sram_compiler.py /home/ywt/gpu-resignoff/openram/configs/sweep_32x256_wpr$wpr.py
  if ls "$d"/*.lef >/dev/null 2>&1; then
    echo "SUCCESS_WPR=$wpr"
    break
  fi
done
echo "SWEEP_DONE $(date -Is)"
