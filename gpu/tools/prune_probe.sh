#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls -l "$R/4_1_cts.odb"
/home/ywt/.local/bin/openroad -python -exit -no_init -no_splash \
  /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/odb_prune_internal_pins.py \
  "$R/4_1_cts.odb" /tmp/prune_probe.odb --dry-run 2>&1 | tail -25
