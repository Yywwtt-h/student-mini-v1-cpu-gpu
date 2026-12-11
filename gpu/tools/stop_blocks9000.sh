#!/bin/bash
set -x
pkill -TERM -f 'gpu_blocks_all.sh' 2>/dev/null
pkill -TERM -f 'gpu_block_run.py' 2>/dev/null
pkill -TERM -f 'student-mini-gpu-block' 2>/dev/null
sleep 4
pkill -KILL -f 'gpu_blocks_all.sh' 2>/dev/null
pkill -KILL -f 'gpu_block_run.py' 2>/dev/null
pkill -KILL -f 'student-mini-gpu-block' 2>/dev/null
pkill -KILL -f 'detail_route.tcl' 2>/dev/null
sleep 1
ps -ef | grep -E 'student-mini-gpu-block|gpu_block_run' | grep -v grep | head -3
echo STOPPED_BLOCKS
