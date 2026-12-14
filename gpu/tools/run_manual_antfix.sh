#!/bin/bash
set -x
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
cp -f "$R/5_2_route.odb" "$W/antenna10.odb"
rm -f "$W"/antfix.odb "$W"/antfix.drc "$W"/antfix.ant
env STUDENT_MINI_ODB="$R/5_2_route.odb" \
    STUDENT_MINI_OUT="$W/antfix.odb" \
    STUDENT_MINI_DRC="$W/antfix.drc" \
    STUDENT_MINI_ANT="$W/antfix.ant" \
    STUDENT_MINI_MAX_LAYER=met4 \
    PATH=/usr/bin:/bin \
    /home/ywt/.local/bin/openroad -exit -no_splash \
    /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/manual_antenna_diodes.tcl \
    > "$W/antfix.log" 2>&1
echo "ANTFIX_EXIT=$?"
grep -E 'ANTFIX_ADDED|ANTENNA_AFTER|ANTFIX_DONE' "$W/antfix.log" | tail -10
echo "drc violations: $(grep -c '^violation type' "$W/antfix.drc" 2>/dev/null)"
if [ -f "$W/antfix.odb" ]; then cp -f "$W/antfix.odb" "$R/5_2_route.odb"; echo REPLACED; fi
