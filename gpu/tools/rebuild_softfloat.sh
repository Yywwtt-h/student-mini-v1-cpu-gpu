#!/bin/bash
exec > /home/ywt/src/softfloat_rebuild.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party/softfloat/build/Linux-x86_64-GCC
grep -n '^CFLAGS' Makefile | head
sed -i 's/^CFLAGS = /CFLAGS = -DTHREAD_LOCAL=thread_local /' Makefile
make clean
make -j2
ls -l softfloat.a
echo "SOFTFLOAT_REBUILD_DONE $(date -Is)"
