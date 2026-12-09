#!/bin/bash
set -e
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
sed -i 's#^export MACRO_PLACEMENT_TCL = .*#export MACRO_PLACEMENT_TCL = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-ring-7400.tcl#' "$C"
grep -E 'DIE_AREA|CORE_AREA|MACRO_PLACEMENT|PLACE_DENSITY' "$C"
P=/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py
python3 - "$P" <<'EOF'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
old = ("        sizes = {'vortex_dp_80x64_w4': (616.18, 272.69), 'vortex_sp_32x1024_w4': (700.26, 661.19),\n"
       "                 'vortex_sp_32x256_w1': (491.18, 383.405), 'vortex_sp_64x128_w8': (543.9, 394.21)}\n")
new = ("        # Rebuild: sizes of the OpenRAM views generated here (the frozen package's views differed).\n"
       "        sizes = {'vortex_dp_80x64_w4': (817.35, 242.83), 'vortex_sp_32x1024_w4': (1068.27, 656.95),\n"
       "                 'vortex_sp_32x256_w1': (651.07, 381.61), 'vortex_sp_64x128_w8': (703.79, 368.24)}\n")
if old not in s:
    raise SystemExit('sizes block not found')
p.write_text(s.replace(old, new))
print('patched quadrant macro sizes')
EOF
