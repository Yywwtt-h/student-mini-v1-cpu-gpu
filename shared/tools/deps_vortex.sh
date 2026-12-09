#!/bin/bash
exec > /home/ywt/src/deps_vortex.log 2>&1
set -x
cd /home/ywt/src/vortex
./ci/install_dependencies.sh
chown -R ywt:ywt /home/ywt/src/vortex
sudo -u ywt bash /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/build_vortex.sh
echo "DEPS_VORTEX_DONE $(date -Is)"
