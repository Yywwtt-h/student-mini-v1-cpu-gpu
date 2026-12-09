#!/bin/bash
set -e
SRC=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools
D=/home/ywt/gpu-resignoff/sources/integration/student-mini
cp "$SRC/gpu_pdn_no_macro.tcl" "$D/gpu_pdn_no_macro.tcl"
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
grep -q '^export PDN_TCL' "$C" || printf 'export PDN_TCL = %s/gpu_pdn_no_macro.tcl\n' "$D" >> "$C"
grep -E 'PDN_TCL|PLACE_PINS' "$C"
