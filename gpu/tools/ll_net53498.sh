#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
/home/ywt/.local/bin/openroad -python -exit -no_init -no_splash \
  /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/odb_net_geom2.py \
  "$R/5_2_route.odb" net53498 2>&1 | tail -10
