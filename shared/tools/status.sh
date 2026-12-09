#!/bin/bash
ls -d /home/ywt/src/* 2>/dev/null
echo ---
for d in orfs-clean-aabf2a vortex; do
  if [ -d "/home/ywt/src/$d/.git" ]; then
    echo "$d: $(git -C /home/ywt/src/$d rev-parse --short HEAD) submodules=$(git -C /home/ywt/src/$d submodule status 2>/dev/null | wc -l)"
  else
    echo "$d: MISSING"
  fi
done
echo ---
tail -5 /home/ywt/src/clone_orfs.log 2>/dev/null
tail -5 /home/ywt/src/clone_vortex.log 2>/dev/null
