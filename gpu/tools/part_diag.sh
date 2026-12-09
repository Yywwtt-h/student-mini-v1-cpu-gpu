#!/bin/bash
PID=2227
if [ ! -d /proc/$PID ]; then echo "PID $PID GONE"; ps -ef | grep quadrant_partition | grep -v grep; exit 0; fi
awk '{print "utime="$14" stime="$15}' /proc/$PID/stat
sleep 5
awk '{print "utime="$14" stime="$15}' /proc/$PID/stat
cat /proc/$PID/wchan 2>/dev/null; echo
which gdb || echo nogdb
