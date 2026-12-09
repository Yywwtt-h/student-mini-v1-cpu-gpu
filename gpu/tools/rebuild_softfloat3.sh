#!/bin/bash
exec > /home/ywt/src/softfloat_rebuild3.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC
make clean
make -j2 SOFTFLOAT_OPTS="-DSOFTFLOAT_ROUND_ODD -DINLINE_LEVEL=5 -DSOFTFLOAT_FAST_DIV32TO16 -DSOFTFLOAT_FAST_DIV64TO32 -DTHREAD_LOCAL=thread_local -fPIC"
grep -m1 'gcc -c' /home/ywt/src/softfloat_rebuild3.log || true
ls -l softfloat.a
echo "SOFTFLOAT_REBUILD3_DONE $(date -Is)"
