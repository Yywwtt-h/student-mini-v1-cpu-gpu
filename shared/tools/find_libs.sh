#!/bin/bash
bin=/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad
ldd "$bin" | grep 'not found' | awk '{print $1}' | while read -r l; do
  echo "== $l"
  find / -name "$l" 2>/dev/null | head -3
done
