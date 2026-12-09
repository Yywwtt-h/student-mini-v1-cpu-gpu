#!/bin/bash
for q in q0_LL q1_LR; do
  echo "===== $q"
  L=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/$q/make.log
  tail -3 "$L"
  ls -l /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/$q/make.log
done
echo === procs
ps -eo pid,etime,pcpu,rss,args --sort=-rss | grep -E 'openroad|make' | grep -v grep | head -6
date +%H:%M
