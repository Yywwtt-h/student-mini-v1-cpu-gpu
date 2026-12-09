#!/bin/bash
exec > /home/ywt/src/clone_vortex.log 2>&1
set -x
cd /home/ywt/src
if [ -d vortex ] && [ ! -d vortex/.git ]; then rm -rf vortex; fi
if [ -d vortex/.git ] && ! git -C vortex rev-parse --verify HEAD >/dev/null 2>&1; then rm -rf vortex; fi
if [ ! -d vortex/.git ]; then
  git clone https://github.com/vortexgpgpu/vortex.git vortex
fi
cd vortex
git checkout -f b8c5a24336026d9d029a67197160eee6b017f262
echo "VORTEX_CLONE_DONE $(date -Is)"
