#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
ls scripts | grep -i macro
grep -rn "MACRO_PLACEMENT_TCL\|cut_rows" scripts/*.tcl | head -10
echo === proc
pgrep -af 'openroad|flow.sh|make floorplan' | grep -v grep | head -5
echo === log
tail -4 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
ls -l results/sky130hd/vortex_physical_top/gpu-flat-fault/ 2>/dev/null | tail -5
