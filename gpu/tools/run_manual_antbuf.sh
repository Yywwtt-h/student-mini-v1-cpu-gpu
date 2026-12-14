#!/bin/bash
set -x
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
cp -f "$R/5_2_route.odb" "$W/antfix2-in.odb"
rm -f "$W"/antbuf.odb "$W"/antbuf.drc "$W"/antbuf.ant
env STUDENT_MINI_ODB="$R/5_2_route.odb" \
    STUDENT_MINI_OUT="$W/antbuf.odb" \
    STUDENT_MINI_DRC="$W/antbuf.drc" \
    STUDENT_MINI_ANT="$W/antbuf.ant" \
    STUDENT_MINI_MAX_LAYER=met4 \
    PATH=/usr/bin:/bin \
    /home/ywt/.local/bin/openroad -exit -no_splash \
    /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/manual_antenna_buffers.tcl \
    > "$W/antbuf.log" 2>&1
echo "ANTBUF_EXIT=$?"
grep -E 'MIDBUF|ANTENNA_AFTER|MIDBUF_DONE|ERROR' "$W/antbuf.log" | tail -12
echo "drc violations: $(grep -c '^violation type' "$W/antbuf.drc" 2>/dev/null)"
if [ -f "$W/antbuf.odb" ]; then cp -f "$W/antbuf.odb" "$R/5_2_route.odb"; echo REPLACED; fi
