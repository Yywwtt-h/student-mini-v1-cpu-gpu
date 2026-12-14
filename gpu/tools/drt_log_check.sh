#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
echo "== 5_2_route.log macro/obs/block"
grep -iE 'macro|obstruct|blocked|no legal|pin access|DRT-0(19[0-9]|2[0-9][0-9])' "$L/5_2_route.log" | tail -25
echo "== 5_1_grt.log macro/obs"
grep -iE 'macro|obstruct|blocked|GRT-0(3|4)' "$L/5_1_grt.log" | tail -20
echo "== detailed route end"
tail -12 "$L/5_2_route.log"
