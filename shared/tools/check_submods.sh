#!/bin/bash
for d in cocogfx cvfpu hardfloat ramulator softfloat; do
  p=/home/ywt/src/vortex/third_party/$d
  printf "%-12s entries=%s\n" "$d" "$(ls -A "$p" 2>/dev/null | wc -l)"
  ls -A "$p" 2>/dev/null | head -3
done
