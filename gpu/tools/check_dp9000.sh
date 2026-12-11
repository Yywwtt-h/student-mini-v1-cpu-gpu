#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls -l "$R"/3_5_place_dp.odb "$R"/4_1_cts.odb 2>/dev/null
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
echo === dp log tail
tail -8 "$L/3_5_place_dp.log" 2>/dev/null
grep -cE 'DPL-0033|overlap|illegal' "$L/3_5_place_dp.log" 2>/dev/null
cat > /tmp/chk.tcl <<'EOF'
read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/3_5_place_dp.odb
check_placement -verbose
puts "CHECK_DONE"
EOF
/home/ywt/.local/bin/openroad -exit -no_splash /tmp/chk.tcl 2>&1 | tail -12
