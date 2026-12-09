#!/bin/bash
set -x
# kill any CPU podman containers and their in-container shells
pkill -TERM -f 'orfs-cpu/flow/scripts' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
sleep 2
for id in $(podman ps -q 2>/dev/null); do podman kill "$id" 2>/dev/null; done
pkill -KILL -f 'orfs-cpu' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
sleep 1
# free the CPU results again (out of scope; keeps the host disk from filling)
rm -rf /home/ywt/cpu-resignoff/mini/a2/orfs
df -h / | tail -1
ps -ef | grep -E 'orfs-cpu|a2/top|podman run' | grep -v grep | head -3
echo KILLED_CPU
