#!/bin/bash
set -x
pkill -TERM -f 'cpu-resignoff/a2' 2>/dev/null
pkill -TERM -f 'cpu-resignoff/orfs-flow' 2>/dev/null
sleep 3
pkill -KILL -f 'cpu-resignoff/a2' 2>/dev/null
pkill -KILL -f 'cpu-resignoff/orfs-flow' 2>/dev/null
sleep 1
ps -ef | grep -E 'cpu-resignoff|openroad' | grep -v grep | head -3
free -g | head -2
echo CPU_STOPPED
