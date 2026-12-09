#!/bin/bash
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
sed -i 's/^export CORE_AREA = .*/export CORE_AREA = 10 10 7390 7390/' "$C"
cat "$C"
