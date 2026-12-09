#!/bin/bash
cd /home/ywt/src
for d in orfs-clean-aabf2a vortex OpenRAM verilator vortex-toolchain-prebuilt; do
  if [ -d "$d/.git" ]; then
    echo "=== $d $(git -C $d rev-parse --short HEAD 2>/dev/null) size=$(du -sh $d | cut -f1)"
  else
    echo "=== $d MISSING"
  fi
done
echo "--- orfs submodules"
git -C orfs-clean-aabf2a submodule status --recursive 2>/dev/null | awk '{print $1, $2}' | head -20
echo "--- toolchain dir"
ls vortex-toolchain-prebuilt 2>/dev/null | head
echo "--- pids"
pgrep -af 'fetch_all|git fetch' | head
