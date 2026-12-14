#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
echo "== split log"
grep -E 'ANTENNA_SPLIT|ANTENNA_AFTER|BEFORE' "$W"/antenna4-split.log 2>/dev/null | tail -5
echo "== antenna4.ant"
python3 - "$W/antenna4.ant" <<'PY'
import sys
net=''; pin=''
for line in open(sys.argv[1],errors='replace'):
    if line.startswith('Net:'): net=line.strip()
    elif line.strip().startswith('Pin:'): pin=line.strip()
    elif 'VIOLATED' in line:
        print(net); print('  ',pin); print('  ',line.strip())
PY
