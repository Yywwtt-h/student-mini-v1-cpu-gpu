#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_openroad7.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
cmake --build build --target openroad -j 3
cmake --build build --target sta -j 3
cmake --install build
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/tools/openroad-install/bin/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/tools/openroad-install/bin/sta /home/ywt/.local/bin/sta
/home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "BUILD_OPENROAD7_DONE $(date -Is)"
