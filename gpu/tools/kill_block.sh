#!/bin/bash
# usage: kill_block.sh q0_LL
k=${1:?block key}
echo "before:"
ps -eo pid,etime,args | grep -E "gpu_block_run.py.*${k}|student-mini-gpu-block-${k}" | grep -v grep
for p in $(ps -eo pid,args | grep -E "student-mini-gpu-block-${k}|gpu_block_run.py.*${k}" | grep -v grep | awk '{print $1}'); do
  echo "kill $p"; kill -TERM "$p" 2>/dev/null
done
sleep 10
for p in $(ps -eo pid,args | grep -E "student-mini-gpu-block-${k}|gpu_block_run.py.*${k}" | grep -v grep | awk '{print $1}'); do
  echo "kill -9 $p"; kill -9 "$p" 2>/dev/null
done
sleep 2
echo "after:"
ps -eo pid,etime,args | grep -E "gpu_block_run.py.*${k}|student-mini-gpu-block-${k}" | grep -v grep || echo "none"
free -g | head -2
