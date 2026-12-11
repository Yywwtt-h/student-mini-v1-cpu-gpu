#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/4_1_cts.log
grep -inE 'inserted|skew|latency|clock buffer|repair|useful|delay' "$L" | head -30
echo === tail
tail -15 "$L"
