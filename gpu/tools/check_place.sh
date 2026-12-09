#!/bin/bash
L=/home/ywt/gpu-resignoff/logs/gpu_flat_place.log
grep -E '^(make\[|\[INFO|\[WARNING|Elapsed time|Log  )' "$L" | tail -8
echo === stage
grep -oE '^(2_[0-9a-z_]+|3_[0-9a-z_]+|4_[0-9a-z_]+)' "$L" | tail -5
tail -2 "$L"
ps -o pid,etime,rss,args -C openroad 2>/dev/null | head -4
free -g | head -2
