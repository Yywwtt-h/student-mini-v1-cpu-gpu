#!/bin/bash
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL/5_2_route.tmp.log
grep -nE 'Number of violations|Start [0-9]+(st|nd|rd|th) optimization|violation type|Short|Spacing|MinArea|PinAccess|DRT-0199|DRT-0800|DRT-0801' "$L" | tail -20
echo ===
grep -nE 'Number of violations|Start [0-9]+(st|nd|rd|th) optimization|violation type|Short|Spacing|MinArea|PinAccess|DRT-0199|DRT-0800|DRT-0801' /home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/5_2_route.tmp.log | tail -12
