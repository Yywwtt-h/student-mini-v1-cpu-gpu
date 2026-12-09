#!/bin/bash
exec > /home/ywt/src/clone_openram.log 2>&1
set -x
cd /home/ywt/src
if [ -d OpenRAM ] && [ ! -d OpenRAM/.git ]; then rm -rf OpenRAM; fi
if [ -d OpenRAM/.git ] && ! git -C OpenRAM rev-parse --verify HEAD >/dev/null 2>&1; then rm -rf OpenRAM; fi
if [ ! -d OpenRAM/.git ]; then
  git clone https://github.com/VLSIDA/OpenRAM.git OpenRAM
fi
cd OpenRAM
git checkout -f b2b069ce119d1488cbe6883b2240bceb5c7ce29a
echo "OPENRAM_CLONE_DONE $(date -Is)"
