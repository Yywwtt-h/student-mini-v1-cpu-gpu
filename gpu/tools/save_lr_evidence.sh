#!/bin/bash
set -x
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/lr-9000
mkdir -p "$OUT"
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
cp -f "$W/completion.json" "$OUT/"
cp -f "$W/antenna.json" "$OUT/"
cp -f "$W/antenna5.drc" "$OUT/"
cp -f "$L/5_2_route.json" "$OUT/"
cp -f "$R/vortex_physical_top_q1.lef" "$OUT/" 2>/dev/null
sed -n '96183,96680p' /home/ywt/gpu-resignoff/logs/q1_sta2.log > "$OUT/worst_paths.txt" 2>/dev/null
ls -l "$OUT"
du -sh "$OUT"
