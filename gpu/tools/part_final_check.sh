#!/bin/bash
D=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/5a5003c032039c50eda980162ab2c2cc0dfe58ce95b75afae95ffad71dec5f1f
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/show_keys.py "$D/completion.json" 2>/dev/null | grep -E 'status|reason|cut_nets|macros|quadrants|artifacts'
echo === modules
grep -c '^module ' "$D/quad.v"
grep '^module ' "$D/quad.v" | head -6
