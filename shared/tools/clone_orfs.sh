#!/bin/bash
exec > /home/ywt/src/clone_orfs.log 2>&1
set -x
cd /home/ywt/src
if [ -d orfs-clean-aabf2a ] && [ ! -d orfs-clean-aabf2a/.git ]; then rm -rf orfs-clean-aabf2a; fi
if [ -d orfs-clean-aabf2a/.git ] && ! git -C orfs-clean-aabf2a rev-parse --verify HEAD >/dev/null 2>&1; then rm -rf orfs-clean-aabf2a; fi
if [ ! -d orfs-clean-aabf2a/.git ]; then
  git clone https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts.git orfs-clean-aabf2a
fi
cd orfs-clean-aabf2a
git checkout -f aabf2a397059704f68ddafe7e2c8bd1a0e7c65f5
git submodule update --init --recursive
echo "ORFS_CLONE_DONE $(date -Is)"
