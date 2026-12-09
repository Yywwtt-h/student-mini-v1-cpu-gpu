#!/bin/bash
PID=$(pgrep -f gpu_quadrant_partition.tcl | head -1)
ps -o pid,etime,pcpu,rss,args -p "$PID" 2>/dev/null | tail -1
echo ===
D=$(ls -d /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/*/ | head -1)
ls -l "$D"
echo ===
stat -c '%y %s' "$D/partition.log"
date +%H:%M:%S
