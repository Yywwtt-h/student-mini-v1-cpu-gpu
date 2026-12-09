#!/bin/bash
R=/home/ywt/src/vortex/third_party/ramulator
S=/home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC/softfloat.a
g++ -shared -o /tmp/t2.so "$S" -L"$R" -lramulator 2>&1 | head -20
ls -l /tmp/t2.so 2>/dev/null
file "$R/libramulator.so"
ldd "$R/libramulator.so" | grep 'not found' | head || true
