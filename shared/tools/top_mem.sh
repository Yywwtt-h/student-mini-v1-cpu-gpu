#!/bin/bash
ps -eo pid,ppid,rss,etime,args --sort=-rss | head -12
echo ===
podman ps -a --format '{{.Names}} {{.Status}}' 2>/dev/null | head
echo ===
free -g | head -2
