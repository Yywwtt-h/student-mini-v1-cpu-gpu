#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
echo "== upsize log"
grep -E 'UPSIZE|ANTENNA_AFTER' "$W"/antenna5-upsize.log 2>/dev/null | tail -6
echo "== antenna5.ant"
python3 - "$W/antenna5.ant" <<'PY'
import sys
net=''; pin=''
for line in open(sys.argv[1],errors='replace'):
    if line.startswith('Net:'): net=line.strip()
    elif line.strip().startswith('Pin:'): pin=line.strip()
    elif 'VIOLATED' in line:
        print(net); print('  ',pin); print('  ',line.strip())
PY
