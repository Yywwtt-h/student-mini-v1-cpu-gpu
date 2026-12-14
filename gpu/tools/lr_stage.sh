#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== make.log tail"; tail -8 "$W/make.log" 2>/dev/null
echo "== current stage logs"
L=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
for f in 2_1_floorplan.log 2_2_floorplan_macro.log 3_1_place_gp.log 3_3_place_gp.log; do
  [ -f "$L/$f" ] && { echo "-- $f $(stat -c %y "$L/$f" | cut -d' ' -f2 | cut -d. -f1)"; tail -2 "$L/$f"; }
done
echo "== warnings/errors"
grep -iE 'error|\[ERROR|pin.*not.*found' "$L"/2_1_floorplan.log 2>/dev/null | tail -3
date +%H:%M
