#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
echo "== antenna2.ant violations"
python3 - "$W/antenna2.ant" <<'PY'
import sys
net=''; pin=''
for line in open(sys.argv[1],errors='replace'):
    if line.startswith('Net:'): net=line.strip()
    elif line.strip().startswith('Pin:'): pin=line.strip()
    elif 'VIOLATED' in line:
        print(net); print('  ',pin); print('  ',line.strip())
PY
echo "== drc"; grep -c '^violation type' "$W"/antenna2.drc 2>/dev/null
echo "== state"; tail -20 "$W"/antenna.json
