#!/bin/bash
exec > /home/ywt/src/setup_orfs_deps.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a
export SUDO_USER=ywt
./setup.sh
echo "ORFS_DEPS_DONE $(date -Is)"
