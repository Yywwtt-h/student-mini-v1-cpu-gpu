#!/bin/bash
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
sed -i 's/^export DIE_AREA = .*/export DIE_AREA = 0 0 7400 7400/' "$C"
sed -i 's/^export CORE_AREA = .*/export CORE_AREA = 100 100 7300 7300/' "$C"
sed -i 's#^export MACRO_PLACEMENT_TCL = .*#export MACRO_PLACEMENT_TCL = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-placement-7400.tcl#' "$C"
grep -E 'DIE_AREA|CORE_AREA|MACRO_PLACEMENT' "$C"
