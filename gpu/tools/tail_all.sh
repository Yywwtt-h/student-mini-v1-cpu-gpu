#!/bin/bash
echo === logtail
tail -25 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
echo === shellout
tail -30 "$1" 2>/dev/null
echo === mem
free -g | head -2
dmesg 2>/dev/null | tail -5
