#!/bin/bash
set -e
cd /home/ywt/gpu-resignoff/sources
/home/ywt/.local/bin/openroad -exit -no_splash /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/dump_macro_insts.tcl 2>&1 \
  | grep '^MACRO_INST ' | sed 's/^MACRO_INST //' > build/student-mini/gpu-flat-fault/macro-insts.txt
wc -l build/student-mini/gpu-flat-fault/macro-insts.txt
head -2 build/student-mini/gpu-flat-fault/macro-insts.txt
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/2_1_floorplan.odb
