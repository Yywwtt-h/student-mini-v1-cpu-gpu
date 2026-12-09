#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/orfs_deps.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a
./etc/DependencyInstaller.sh -all
echo "ORFS_DEPS_DONE $(date -Is)"
