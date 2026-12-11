#!/bin/bash
for q in q0_LL q1_LR; do
  echo "==== $q"
  L=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/$q/make.log
  if [ -f "$L" ]; then tail -3 "$L"; grep -cE 'Start [0-9]+(st|nd|rd|th) optimization|DRT-0199' "$L" 2>/dev/null | sed 's/^/DRT_rounds_lines: /'; else echo '(no make.log)'; fi
done
echo === procs
ps -eo pid,etime,pcpu,rss,args --sort=-rss | grep -E 'openroad.*student-mini-gpu-block|make.*gpu-block' | grep -v grep | head -4
free -g | head -2
date +%H:%M
