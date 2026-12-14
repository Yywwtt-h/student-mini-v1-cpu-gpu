#!/bin/bash
echo "before:"
ps -eo pid,etime,args | grep -E 'gpu_block_run|student-mini-gpu-block-q0_LL' | grep -v grep
for p in $(ps -eo pid,args | grep -E 'student-mini-gpu-block-q0_LL|gpu_block_run.py.*q0_LL' | grep -v grep | awk '{print $1}'); do
  echo "kill $p"
  kill -TERM "$p" 2>/dev/null
done
sleep 10
for p in $(ps -eo pid,args | grep -E 'student-mini-gpu-block-q0_LL|gpu_block_run.py.*q0_LL' | grep -v grep | awk '{print $1}'); do
  echo "kill -9 $p"
  kill -9 "$p" 2>/dev/null
done
sleep 2
echo "after:"
ps -eo pid,etime,args | grep -E 'gpu_block_run|student-mini-gpu-block-q0_LL' | grep -v grep || echo "none"
free -g | head -2
