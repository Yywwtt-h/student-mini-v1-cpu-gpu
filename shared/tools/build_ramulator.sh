#!/bin/bash
exec > /home/ywt/src/ramulator_build.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party/ramulator
rm -rf build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 2
find build -name 'libramulator*'
lib=$(find build -name 'libramulator.*' | head -1)
cp -f "$lib" .
ls -l libramulator*
echo "RAMULATOR_BUILD_DONE $(date -Is)"
