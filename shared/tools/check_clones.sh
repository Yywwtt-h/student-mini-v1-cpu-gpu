#!/bin/bash
for f in clone_orfs clone_vortex clone_openram clone_misc; do
  echo "=== $f"
  if [ -f "/home/ywt/src/$f.log" ]; then tail -3 "/home/ywt/src/$f.log"; else echo "(no log)"; fi
done
echo "=== dirs"
du -sh /home/ywt/src/* 2>/dev/null
