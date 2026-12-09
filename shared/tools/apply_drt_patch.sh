#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/fix_openroad_patch.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
git status --porcelain src/drt/src/TritonRoute.cpp || true
if grep -q STUDENT_MINI_DRT_BATCH_SIZE src/drt/src/TritonRoute.cpp; then
  echo PATCH_ALREADY_PRESENT
  exit 0
fi
patch -p1 --forward < /home/ywt/gpu-resignoff/sources/third_party/patches/openroad-drt-batch-size.patch
grep -n 'STUDENT_MINI_DRT_BATCH_SIZE' src/drt/src/TritonRoute.cpp
