#!/bin/bash
exec > /home/ywt/src/fetch_all.log 2>&1
set -x
cd /home/ywt/src
for d in orfs-clean-aabf2a vortex OpenRAM vortex-toolchain-prebuilt verilator; do rm -rf "$d"; done
fetch_repo() {
  url="$1"; dir="$2"; sha="$3"
  mkdir -p "$dir"
  cd "$dir"
  git init -q
  git remote add origin "$url"
  git fetch -q --depth 1 origin "$sha"
  git checkout -q FETCH_HEAD
  cd ..
}
fetch_repo https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts.git orfs-clean-aabf2a aabf2a397059704f68ddafe7e2c8bd1a0e7c65f5
fetch_repo https://github.com/vortexgpgpu/vortex.git vortex b8c5a24336026d9d029a67197160eee6b017f262
fetch_repo https://github.com/VLSIDA/OpenRAM.git OpenRAM b2b069ce119d1488cbe6883b2240bceb5c7ce29a
fetch_repo https://github.com/vortexgpgpu/vortex-toolchain-prebuilt.git vortex-toolchain-prebuilt d0e3fed1dbc4bbc882ea7d453d339b8dde874c13
fetch_repo https://github.com/verilator/verilator.git verilator 51cdf52d0f3a3e59b51fd87762646a851e9f4aff
cd orfs-clean-aabf2a
git submodule update --init --recursive --depth 1
echo "FETCH_ALL_DONE $(date -Is)"
