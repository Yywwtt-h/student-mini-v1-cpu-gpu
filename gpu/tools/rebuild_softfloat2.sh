#!/bin/bash
exec > /home/ywt/src/softfloat_rebuild2.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC
make clean
make -j2 SOFTFLOAT_OPTS="-DSOFTFLOAT_ROUND_ODD -DINLINE_LEVEL=5 -DSOFTFLOAT_FAST_DIV32TO16 -DSOFTFLOAT_FAST_DIV64TO32 -DTHREAD_LOCAL=thread_local"
grep -m1 'gcc -c' /home/ywt/src/softfloat_rebuild2.log || true
rm -rf /tmp/sfcheck2 && mkdir /tmp/sfcheck2 && cd /tmp/sfcheck2
ar x /home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC/softfloat.a softfloat_state.o
readelf -s softfloat_state.o | grep softfloat_exceptionFlags
echo "SOFTFLOAT_REBUILD2_DONE $(date -Is)"
