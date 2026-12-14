#!/bin/bash
set -x
OR=/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
cmake --build "$OR/build" -j 8
echo "BUILD_EXIT=$?"
cmake --install "$OR/build"
echo "INSTALL_EXIT=$?"
ls -l /home/ywt/tools/openroad-install/bin/openroad
