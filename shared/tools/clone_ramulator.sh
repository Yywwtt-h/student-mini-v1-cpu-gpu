#!/bin/bash
exec > /home/ywt/src/ramulator_clone.log 2>&1
set -x
cd /home/ywt/src/vortex/third_party
rm -rf ramulator
git clone --depth 1 https://github.com/CMU-SAFARI/ramulator2.git ramulator
cd ramulator
git fetch --depth 1 origin e62c84a6f0e06566ba6e182d308434b4532068a5
git checkout -f FETCH_HEAD
ls src | head
echo "RAMULATOR_DONE $(date -Is)"
