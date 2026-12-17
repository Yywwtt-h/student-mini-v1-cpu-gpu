#!/bin/bash
# Re-run the detailed worst-path STA report from the v3 routed netlists.
# Inputs are the already produced v3 top route and the four 9000-era block
# routes (hashes recorded alongside the generated handcalc JSON).
set -euo pipefail
REPO=${REPO:-/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu}
FLOW=${FLOW:-/home/ywt/src/orfs-clean-aabf2a/flow}
ROOT=${ROOT:-/home/ywt/gpu-resignoff/sources}
TOP=${TOP:-$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-794b653968028600}
STD=${STD:-$FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib}
SRAM=${SRAM:-$(ls "$ROOT"/build/openram/vortex-banked/*/*_TT_1p8V_25C.lib)}
Q0=${Q0:-$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL}
Q1=${Q1:-$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR}
Q2=${Q2:-$FLOW/results/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL}
Q3=${Q3:-$FLOW/results/sky130hd/vortex_physical_top_q3/student-mini-gpu-block-q3_UR}
OUT=${OUT:-$REPO/gpu/evidence/handcalc/sta-fields}
mkdir -p "$OUT"
env STUDENT_MINI_LIBS="$STD $SRAM" \
    STUDENT_MINI_TOP_V="$TOP/6_final.v" \
    STUDENT_MINI_TOP_SPEF="$TOP/6_final.spef" \
    STUDENT_MINI_SDC="$TOP/6_final.sdc" \
    STUDENT_MINI_BLOCKS="vortex_physical_top_q0_inst $Q0/6_final.v $Q0/6_final.spef vortex_physical_top_q1_inst $Q1/6_final.v $Q1/6_final.spef vortex_physical_top_q2_inst $Q2/6_final.v $Q2/6_final.spef vortex_physical_top_q3_inst $Q3/6_final.v $Q3/6_final.spef" \
    STUDENT_MINI_TOP=vortex_physical_top \
    STUDENT_MINI_FIELDS_REPORT="$OUT/sta-fields.rpt" \
    PATH=/usr/bin:/bin \
    /home/ywt/.local/bin/sta -exit -no_splash "$REPO/gpu/analysis/scripts/sta_path_fields.tcl" \
    > "$OUT/sta-fields.log" 2>&1
grep -E 'STUDENT_MINI_FIELDS|worst slack' "$OUT/sta-fields.log" | tail -10
