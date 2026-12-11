#!/bin/bash
cat > /tmp/chk2.tcl <<'EOF'
read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/3_5_place_dp.odb
check_placement -verbose
puts "CHECK2_DONE"
EOF
/home/ywt/.local/bin/openroad -exit -no_splash /tmp/chk2.tcl > /tmp/chk2.log 2>&1
grep -iE 'overlap|violation|illegal|DPL|CHECK2_DONE' /tmp/chk2.log | tail -20
echo === grt congestion
R=/home/ywt/src/orfs-clean-aabf2a/flow/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls -l "$R" 2>/dev/null
grep -m1 -A4 'Final congestion' /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_1_grt.tmp.log 2>/dev/null | head -8
