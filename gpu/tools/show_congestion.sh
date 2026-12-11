#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_1_grt.tmp.log
grep -inE 'overflow|congestion|Final' "$L" | tail -15
echo === report head
R=/home/ywt/src/orfs-clean-aabf2a/flow/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
head -40 "$R/congestion-15.rpt"
