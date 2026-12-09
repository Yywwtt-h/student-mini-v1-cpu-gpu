#!/bin/bash
exec > /home/ywt/src/build_vortex.log 2>&1
set -x
cd /home/ywt/src/vortex
mkdir -p build
cd build
../configure --xlen=32 --tooldir=/home/ywt/tools/vortex-tools --osversion=ubuntu/focal
make -j2
make install
echo "BUILD_VORTEX_DONE $(date -Is)"
