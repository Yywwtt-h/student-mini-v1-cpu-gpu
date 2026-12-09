#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_openroad8.log 2>&1
set -x
mv /home/ywt/tools/or-tools/lib/cmake/absl.bak /home/ywt/tools/or-tools/lib/cmake/absl 2>/dev/null || true
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
rm -rf build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/home/ywt/tools/openroad-install \
  -DCMAKE_PREFIX_PATH="/home/ywt/tools/or-tools;/home/ywt/tools/usrlocal" \
  -Dabsl_DIR=/home/ywt/tools/or-tools/lib/cmake/absl \
  -DCMAKE_CXX_FLAGS="-I/home/ywt/tools/or-tools/include" \
  -DCMAKE_EXE_LINKER_FLAGS="-L/home/ywt/tools/or-tools/lib -Wl,-rpath,/home/ywt/tools/or-tools/lib -Wl,--no-as-needed" \
  -DBUILD_GUI=OFF -DENABLE_TESTS=OFF
cmake --build build --target openroad -j 3
cmake --build build --target sta -j 3
cmake --install build
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/tools/openroad-install/bin/sta /home/ywt/.local/bin/sta
LD_LIBRARY_PATH=/home/ywt/tools/or-tools/lib /home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "BUILD_OPENROAD8_DONE $(date -Is)"
