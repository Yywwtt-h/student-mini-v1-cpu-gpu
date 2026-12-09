#!/bin/bash
for c in magic netgen klayout; do
  printf "%-8s " "$c"
  command -v "$c" || echo MISSING
done
PDK=/home/ywt/cpu-resignoff/mini/a2/pdk/share/pdk
echo "--- tech dirs"; ls "$PDK/sky130A/libs.tech" | head
[ -f "$PDK/sky130A/libs.tech/magic/sky130A.magicrc" ] && echo MAGICRC_OK || echo MAGICRC_MISSING
[ -f "$PDK/sky130A/libs.tech/netgen/setup.tcl" ] && echo NETGENRC_OK || echo NETGENRC_MISSING
