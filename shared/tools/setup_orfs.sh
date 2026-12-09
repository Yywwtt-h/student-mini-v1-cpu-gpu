#!/bin/bash
exec > /home/ywt/src/setup_orfs.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a
git -C tools/OpenROAD rev-parse HEAD
git -C tools/yosys rev-parse HEAD
# apply the DRT batch-size patch (idempotent)
if ! grep -q STUDENT_MINI_DRT_BATCH_SIZE tools/OpenROAD/src/drt/src/TritonRoute.cpp; then
  git -C tools/OpenROAD apply /home/ywt/gpu-resignoff/sources/third_party/patches/openroad-drt-batch-size.patch
fi
grep -n STUDENT_MINI_DRT_BATCH_SIZE tools/OpenROAD/src/drt/src/TritonRoute.cpp
# install the ORFS pinned dependencies (or-tools, boost, etc.)
export SUDO_USER=ywt
./setup.sh
# build OpenROAD, Yosys and plugins; 3 threads to stay inside 12 GiB
./build_openroad.sh -o -t 3
mkdir -p /home/ywt/.local/bin
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/install/OpenROAD/bin/openroad /home/ywt/.local/bin/openroad
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/install/OpenROAD/bin/openroad /home/ywt/.local/bin/openroad-drtbatch
ln -sfn /home/ywt/src/orfs-clean-aabf2a/tools/install/OpenROAD/bin/sta /home/ywt/.local/bin/sta
/home/ywt/.local/bin/openroad -version || true
/home/ywt/.local/bin/sta -version || true
echo "SETUP_ORFS_DONE $(date -Is)"
