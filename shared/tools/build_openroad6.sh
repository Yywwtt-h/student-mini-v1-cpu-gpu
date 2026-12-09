#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_openroad6.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
rm -rf build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/home/ywt/tools/openroad-install \
  -DCMAKE_PREFIX_PATH="/home/ywt/tools/or-tools;/home/ywt/tools/usrlocal" \
  -Dabsl_DIR=/usr/lib/x86_64-linux-gnu/cmake/absl \
  -DBUILD_GUI=OFF -DENABLE_TESTS=OFF
cmake --build build --target openroad -j 3
cmake --build build --target sta -j 3
cmake --install build
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/tools/openroad-install/bin/sta /home/ywt/.local/bin/sta
/home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "BUILD_OPENROAD6_DONE $(date -Is)"
