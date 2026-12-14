#!/bin/bash
exec > /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR/antenna5.log 2>&1
set -x
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_2_route.odb
env STUDENT_MINI_ODB="$R" \
    STUDENT_MINI_OUT="$W/antenna5.odb" \
    STUDENT_MINI_DRC="$W/antenna5.drc" \
    STUDENT_MINI_ANT="$W/antenna5.ant" \
    STUDENT_MINI_MAX_LAYER=met4 \
    STUDENT_MINI_ANTENNA_MODE=split \
    /home/ywt/.local/bin/openroad -exit -no_splash \
    /home/ywt/gpu-resignoff/sources/integration/student-mini/antenna_round.tcl
echo "SPLIT_ROUND_EXIT=$?"
