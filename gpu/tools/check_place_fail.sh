#!/bin/bash
L=/home/ywt/gpu-resignoff/logs/gpu_flat_place.log
grep -n 'Error\|ERROR\|make\[' "$L" | tail -8
echo === tail
tail -12 "$L"
echo === results
ls /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/
