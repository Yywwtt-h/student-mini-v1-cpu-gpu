#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== split log"
grep -E 'ANTENNA_SPLIT|ANTENNA_AFTER|BEFORE' "$W"/antenna11-split.log 2>/dev/null | tail -5
echo "== antenna11.ant violations (net/pin/violated line)"
python3 - "$W/antenna11.ant" <<'PY'
import re,sys
cur=None; pin=None
for line in open(sys.argv[1],errors='replace'):
    if line.startswith('Net:'): cur=line.strip()
    elif line.strip().startswith('Pin:'): pin=line.strip()
    elif 'VIOLATED' in line:
        print(cur); print('  ',pin); print('  ',line.strip())
PY
