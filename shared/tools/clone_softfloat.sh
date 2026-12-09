#!/bin/bash
exec > /home/ywt/src/softfloat_clone.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party
rm -rf softfloat
git clone --depth 1 https://github.com/ucb-bar/berkeley-softfloat-3.git softfloat
cd softfloat
git fetch --depth 1 origin b51ef8f3201669b2288104c28546fc72532a1ea4
git checkout -f FETCH_HEAD
ls source/include | head
echo "SOFTFLOAT_DONE $(date -Is)"
