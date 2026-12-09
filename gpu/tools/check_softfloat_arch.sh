#!/bin/bash
A=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/49ccc2c42ecf09d67d671dbb776f39fa457296729aa3c89025768a175e339d89/source/third_party/softfloat/build/Linux-x86_64-GCC/softfloat.a
S=/home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC/softfloat.a
ls -l "$A" "$S"
file "$A" "$S"
ar t "$A" | head -3
ar t "$S" | head -3
cmp "$A" "$S" && echo IDENTICAL || echo DIFFER
# check one member architecture
rm -rf /tmp/sfcheck && mkdir -p /tmp/sfcheck && cd /tmp/sfcheck && ar x "$S" f32_add.o && file f32_add.o
