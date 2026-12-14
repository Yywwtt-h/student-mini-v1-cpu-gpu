#!/bin/bash
OR=/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD
echo "== build dirs"
ls -d "$OR"/build* 2>/dev/null
ls "$OR"/build/CMakeCache.txt 2>/dev/null && echo HAS_CACHE
echo "== install bin"
ls -l /home/ywt/tools/openroad-install/bin/openroad 2>/dev/null
echo "== cmake/ninja"
which cmake ninja 2>/dev/null
echo "== build src binary"
ls -l "$OR"/build/src/openroad "$OR"/build/bin/openroad 2>/dev/null
