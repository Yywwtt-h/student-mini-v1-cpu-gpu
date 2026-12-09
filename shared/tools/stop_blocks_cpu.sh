#!/bin/bash
set -x
pkill -TERM -f 'gpu_block_run.py' 2>/dev/null
pkill -TERM -f 'vortex_physical_top_q[0-3].*/student-mini-gpu-block' 2>/dev/null
sleep 3
pkill -KILL -f 'gpu_block_run.py' 2>/dev/null
pkill -KILL -f 'student-mini-gpu-block' 2>/dev/null
# CPU work is out of scope and keeps coming back; stop it and its shell drivers
pkill -TERM -f '/home/ywt/cpu-resignoff/orfs-flow/flow/scripts' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
sleep 2
for id in $(podman ps -q 2>/dev/null); do podman kill "$id" 2>/dev/null; done
pkill -KILL -f '/home/ywt/cpu-resignoff/orfs-flow' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
sleep 1
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/patch_clip_budget.py
ps -ef | grep -E 'gpu_block_run|student-mini-gpu-block|cpu-resignoff' | grep -v grep | head -3
free -g | head -2
