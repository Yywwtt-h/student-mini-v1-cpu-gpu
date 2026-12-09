#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
for v in PLATFORM PRE_PDN_TCL ADDITIONAL_LEFS ADDITIONAL_LIBS; do
  echo "== $v"
  make -s "print-$v" DESIGN_CONFIG=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk \
    COURSE_ROOT=/home/ywt/gpu-resignoff/sources 2>&1 | head -2
done
