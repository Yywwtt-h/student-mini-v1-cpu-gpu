#!/bin/bash
ps -ef | grep -E 'place_gp|flow.sh|openroad' | grep -v podman | grep -v grep | head -3
echo === end
tail -c 800 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
echo
echo === size
wc -l /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
free -g | head -2
