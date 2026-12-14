#!/bin/bash
echo "== floorplan.tcl 100-130"
sed -n '100,130p' /home/ywt/src/orfs-clean-aabf2a/flow/scripts/floorplan.tcl
echo "== block clk_i pin"
sed -n '10,20p' /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/vortex_physical_top_q1.lef
echo "== MIN_CLK usage anywhere"
grep -rn 'MIN_CLK_ROUTING_LAYER' /home/ywt/src/orfs-clean-aabf2a/flow/ 2>/dev/null | grep -v '.git' | head
