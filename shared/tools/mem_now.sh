#!/bin/bash
ps -eo pid,rss,etime,args --sort=-rss | head -5
echo ===
free -g | head -2
echo ===
ls -l /tmp/t_pdn.tcl 2>/dev/null
echo ===
uptime
