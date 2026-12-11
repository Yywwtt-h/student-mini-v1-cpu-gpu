#!/bin/bash
set -x
R=/home/ywt/src/orfs-clean-aabf2a/flow
rm -rf "$R"/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR \
       "$R"/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR \
       "$R"/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
rm -rf /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
ls /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/ | head
echo CLEANED_LR
