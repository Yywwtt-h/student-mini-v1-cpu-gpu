#!/bin/bash
# Full-chip sign-off STA over the routed top (6_final.v + 6_final.spef) and the four routed blocks.
set -euo pipefail
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
ROOT=/home/ywt/gpu-resignoff/sources
TDIR=$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0
OUT=$ROOT/build/student-mini/top-real
mkdir -p "$OUT"
test -s "$TDIR/6_final.v" || { echo "missing $TDIR/6_final.v (top route not finished)" >&2; exit 1; }
STD=$FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
SRAM=$(ls "$ROOT"/build/openram/vortex-banked/*/*_TT_1p8V_25C.lib)
Q0=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
Q1=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
Q2=$FLOW/results/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL
Q3=$FLOW/results/sky130hd/vortex_physical_top_q3/student-mini-gpu-block-q3_UR
env STUDENT_MINI_LIBS="$STD $SRAM" \
    STUDENT_MINI_TOP_V="$TDIR/6_final.v" \
    STUDENT_MINI_TOP_SPEF="$TDIR/6_final.spef" \
    STUDENT_MINI_SDC="$TDIR/6_final.sdc" \
    STUDENT_MINI_BLOCKS="vortex_physical_top_q0_inst $Q0/6_final.v $Q0/6_final.spef vortex_physical_top_q1_inst $Q1/6_final.v $Q1/6_final.spef vortex_physical_top_q2_inst $Q2/6_final.v $Q2/6_final.spef vortex_physical_top_q3_inst $Q3/6_final.v $Q3/6_final.spef" \
    STUDENT_MINI_TOP=vortex_physical_top \
    STUDENT_MINI_REPORT="$OUT/fullchip.rpt" \
    PATH=/usr/bin:/bin \
    /home/ywt/.local/bin/sta -exit -no_splash "$ROOT/integration/student-mini/gpu_fullchip_sta.tcl" \
    > "$OUT/sta-real.log" 2>&1
grep -E 'worst slack|tns|STUDENT_MINI_FULLCHIP_(SETUP|HOLD|COMPLETE)' "$OUT/sta-real.log" | tail -10
