#!/bin/bash
for i in 1 2 3 4 5 6; do
  up=$(cut -d. -f1 /proc/uptime)
  n=$(ps -ef | grep -c '[w]sl')
  echo "$(date +%H:%M:%S) uptime_s=$up"
  sleep 30
done
