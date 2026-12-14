#!/bin/bash
# Stop the running top-level GRT (GPU top variant student-mini-gpu-final-c792...).
echo "before:"
ps -eo pid,etime,args | grep -E 'top_grt_fulllayers|student-mini-gpu-final-c792b6f5d8adb6d0|global_route.tcl' | grep -v grep | head -10
for p in $(ps -eo pid,args | grep -E 'top_grt_fulllayers|student-mini-gpu-final-c792b6f5d8adb6d0|global_route.tcl' | grep -v grep | awk '{print $1}'); do
  echo "TERM $p"; kill -TERM "$p" 2>/dev/null
done
sleep 10
for p in $(ps -eo pid,args | grep -E 'top_grt_fulllayers|student-mini-gpu-final-c792b6f5d8adb6d0|global_route.tcl' | grep -v grep | awk '{print $1}'); do
  echo "KILL $p"; kill -9 "$p" 2>/dev/null
done
sleep 2
echo "after:"
ps -eo pid,etime,args | grep -E 'top_grt_fulllayers|student-mini-gpu-final-c792b6f5d8adb6d0|global_route.tcl' | grep -v grep || echo none
free -g | head -2
