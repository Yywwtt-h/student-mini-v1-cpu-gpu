#!/bin/bash
set -x
ps -o pid,ppid,etime,args -p 695 2>/dev/null | tail -2
pkill -TERM -f 'a2/top/config_bank' 2>/dev/null
pkill -TERM -f 'bankrebuild_' 2>/dev/null
sleep 3
podman ps -q 2>/dev/null | while read id; do podman kill "$id" 2>/dev/null; done
sleep 2
pkill -KILL -f 'a2/top' 2>/dev/null
sleep 1
ps -ef | grep -E 'a2/top|bankrebuild|podman run' | grep -v grep | head -3
free -g | head -2
