#!/bin/bash
exec > /home/ywt/src/vortex_submodules.log 2>&1
set -x
cd /home/ywt/src/vortex
git submodule update --init --recursive --depth 1
git submodule status
echo "VORTEX_SUBMODULES_DONE $(date -Is)"
