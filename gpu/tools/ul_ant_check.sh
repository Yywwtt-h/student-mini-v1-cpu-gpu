#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q2_UL
for n in 1 2; do
  f="$W/antenna$n.drc"
  [ -f "$f" ] && echo "round $n drc $(grep -c '^violation type' "$f")"
done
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
