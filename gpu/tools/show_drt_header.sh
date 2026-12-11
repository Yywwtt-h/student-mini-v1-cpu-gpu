#!/bin/bash
L=$(ls /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/*/student-mini-gpu-block-q1_LR/5_2_route.tmp.log 2>/dev/null | head -1)
echo "LOG=$L"
sed -n '1286,1306p' "$L"
