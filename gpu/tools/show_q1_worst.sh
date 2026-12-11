#!/bin/bash
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
ls -l "$R"/6_finish.rpt.gz 2>/dev/null
zcat "$R"/6_finish.rpt.gz 2>/dev/null | sed -n '1,70p'
