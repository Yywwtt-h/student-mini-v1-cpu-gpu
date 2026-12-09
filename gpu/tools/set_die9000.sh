#!/bin/bash
set -x
SRC=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools
python3 - <<'EOF'
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gen_ring_placement.py')
s = p.read_text()
s = s.replace("DIE, INSET, CHANNEL = 7400.0, 15.64, 100.0", "DIE, INSET, CHANNEL = 9000.0, 15.64, 100.0")
s = s.replace("macro-ring-7400.tcl", "macro-ring-9000.tcl")
p.write_text(s)
print('generator set to 9000')
EOF
python3 "$SRC/gen_ring_placement.py"
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
sed -i 's/^export DIE_AREA = .*/export DIE_AREA = 0 0 9000 9000/' "$C"
sed -i 's/^export CORE_AREA = .*/export CORE_AREA = 10 10 8990 8990/' "$C"
sed -i 's#^export MACRO_PLACEMENT_TCL = .*#export MACRO_PLACEMENT_TCL = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-ring-9000.tcl#' "$C"
grep -E 'DIE_AREA|CORE_AREA|MACRO_PLACEMENT' "$C"
