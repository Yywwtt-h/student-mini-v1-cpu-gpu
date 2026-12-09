#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
ls -l logs/sky130hd/vortex_physical_top/gpu-flat-fault/ | tail -4
echo === tmplog
tail -5 logs/sky130hd/vortex_physical_top/gpu-flat-fault/2_1_floorplan.tmp.log 2>/dev/null
echo === proc
ps -o pid,etime,pcpu,rss,cmd -p $(pgrep -f 'floorplan.tcl' | head -1) 2>/dev/null
echo === gpu log
tail -2 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
