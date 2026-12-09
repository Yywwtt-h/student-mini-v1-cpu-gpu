#!/bin/bash
exec > /home/ywt/src/clone_misc.log 2>&1
set -x
cd /home/ywt/src
for d in vortex-toolchain-prebuilt verilator; do
  if [ -d "$d" ] && [ ! -d "$d/.git" ]; then rm -rf "$d"; fi
  if [ -d "$d/.git" ] && ! git -C "$d" rev-parse --verify HEAD >/dev/null 2>&1; then rm -rf "$d"; fi
done
if [ ! -d vortex-toolchain-prebuilt/.git ]; then
  git clone https://github.com/vortexgpgpu/vortex-toolchain-prebuilt.git vortex-toolchain-prebuilt
fi
git -C vortex-toolchain-prebuilt checkout -f d0e3fed1dbc4bbc882ea7d453d339b8dde874c13
if [ ! -d verilator/.git ]; then
  git clone https://github.com/verilator/verilator.git verilator
fi
git -C verilator checkout -f 51cdf52d0f3a3e59b51fd87762646a851e9f4aff
echo "MISC_CLONE_DONE $(date -Is)"
