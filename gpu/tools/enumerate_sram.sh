#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/enumerate_sram.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
P=$(ls build/student-mini/gpu-boundary/*/mini_Vortex/project.v | head -1)
Y=/home/ywt/tools/vortex-tools/yosys/bin/yosys
$Y -Q -p "read_verilog -sv $P; hierarchy -check -top Vortex; proc; opt_clean; write_json /home/ywt/gpu-resignoff/results/project.json" 
python3 scripts/enumerate_vortex_sram_variants.py --profile mini \
  --yosys-json /home/ywt/gpu-resignoff/results/project.json \
  --source-verilog "$P" \
  --vortex-root /home/ywt/src/vortex \
  --output /home/ywt/gpu-resignoff/results/gpu-sram-plan.json
echo "ENUMERATE_SRAM_DONE $(date -Is)"
