#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_openroad3.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
rm -rf /home/ywt/tools/or-tools/lib/cmake/Boost-1.87.0
rm -rf build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/home/ywt/tools/openroad-install \
  -DCMAKE_PREFIX_PATH="/home/ywt/tools/or-tools;/home/ywt/tools/usrlocal" \
  -DBUILD_GUI=OFF
cmake --build build -j 3
cmake --install build
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/tools/openroad-install/bin/sta /home/ywt/.local/bin/sta
/home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "BUILD_OPENROAD3_DONE $(date -Is)"
