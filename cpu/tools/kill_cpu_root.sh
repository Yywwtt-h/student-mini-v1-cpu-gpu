#!/bin/bash
kill -TERM 413 2>/dev/null
sleep 3
pkill -TERM -f 'a2s512rb' 2>/dev/null
sleep 2
kill -KILL 413 2>/dev/null
sleep 2
ps -ef | grep -E 'a2s512rb|a2/top' | grep -v grep | head -3
echo ===
free -g | head -2
