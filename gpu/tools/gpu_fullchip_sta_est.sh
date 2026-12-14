#!/bin/bash
# Fallback full-chip STA when the top router cannot finish: use the top CTS database,
# placement-estimated top parasitics, and the real routed block SPEFs.
set -euo pipefail
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
ROOT=/home/ywt/gpu-resignoff/sources
TDIR=$FLOW/results/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0
EST=$ROOT/build/student-mini/top-est
mkdir -p "$EST"
/home/ywt/.local/bin/openroad -exit -no_splash <<TCL
read_db $TDIR/4_cts.odb
write_verilog $EST/top.v
TCL
cp -f "$TDIR/4_cts.sdc" "$EST/top.sdc"
STD=$FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
SRAM=$(ls "$ROOT"/build/openram/vortex-banked/*/*_TT_1p8V_25C.lib)
Q0=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
Q1=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
Q2=$FLOW/results/sky130hd/vortex_physical_top_q2/student-mini-gpu-block-q2_UL
Q3=$FLOW/results/sky130hd/vortex_physical_top_q3/student-mini-gpu-block-q3_UR
env STUDENT_MINI_LIBS="$STD $SRAM" \
    STUDENT_MINI_TOP_V="$EST/top.v" \
    STUDENT_MINI_TOP_SPEF="" \
    STUDENT_MINI_SDC="$EST/top.sdc" \
    STUDENT_MINI_BLOCKS="vortex_physical_top_q0_inst $Q0/6_final.v $Q0/6_final.spef vortex_physical_top_q1_inst $Q1/6_final.v $Q1/6_final.spef vortex_physical_top_q2_inst $Q2/6_final.v $Q2/6_final.spef vortex_physical_top_q3_inst $Q3/6_final.v $Q3/6_final.spef" \
    STUDENT_MINI_TOP=vortex_physical_top \
    STUDENT_MINI_REPORT="$EST/fullchip.rpt" \
    PATH=/usr/bin:/bin \
    /home/ywt/.local/bin/sta -exit -no_splash "$ROOT/integration/student-mini/gpu_fullchip_sta.tcl" \
    > "$EST/sta-est.log" 2>&1
grep -E 'worst slack|tns|STUDENT_MINI_FULLCHIP_(SETUP|HOLD|COMPLETE)' "$EST/sta-est.log" | tail -10
