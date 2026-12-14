#!/bin/bash
R=/home/ywt/gpu-resignoff/sources/build/student-mini/top-est/fullchip.rpt
echo "== first worst path"
sed -n '1,60p' "$R" 2>/dev/null
echo "== start/end/slack lines"
grep -nE 'Startpoint:|Endpoint:|slack \(' "$R" | head -20
