#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
/home/ywt/.local/bin/openroad -python -exit -no_init -no_splash \
  /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/odb_inspect_macro2.py \
  "$R/5_2_route.odb" 2>&1 | tail -70
