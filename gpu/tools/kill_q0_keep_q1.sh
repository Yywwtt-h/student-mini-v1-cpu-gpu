#!/bin/bash
set -x
# memory is exhausted: stop the slower q0 block, keep q1 (7 GB, 46 violations, stubborn-tile phase)
kill -KILL 48137 48136 2>/dev/null
pkill -KILL -f 'student-mini-gpu-block-q0_LL' 2>/dev/null
pkill -KILL -f 'gpu-block-physical/q0_LL' 2>/dev/null
sleep 2
ps -eo pid,etime,pcpu,rss,args | grep -E 'student-mini-gpu-block' | grep -v grep | head -3
free -g | head -2
