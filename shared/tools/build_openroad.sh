#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_openroad.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
if ! grep -q STUDENT_MINI_DRT_BATCH_SIZE src/drt/src/TritonRoute.cpp; then
  git apply /home/ywt/gpu-resignoff/sources/third_party/patches/openroad-drt-batch-size.patch
fi
grep -n STUDENT_MINI_DRT_BATCH_SIZE src/drt/src/TritonRoute.cpp
./etc/Build.sh -cmake-build -dir=/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/build -threads=3
cmake --build /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/build --target install -j 3
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/build/src/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/build/src/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/build/src/sta /home/ywt/.local/bin/sta
/home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "BUILD_OPENROAD_DONE $(date -Is)"
