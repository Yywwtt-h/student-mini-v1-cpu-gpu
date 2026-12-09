#!/bin/bash
echo === log
tail -20 /home/ywt/gpu-resignoff/logs/gpu_flat_gp.log
echo === results
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/ | grep -E '3_3|3_place'
echo === proc
ps -ef | grep 3_3_place_gp | grep -v grep | head -2
free -g | head -2
