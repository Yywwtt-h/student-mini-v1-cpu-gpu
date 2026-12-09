#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
grep -n 'place_pins\|PLACE_PIN' scripts/floorplan.tcl | head
echo ===
grep -rn 'PLACE_PINS_ARGS\|place_pins' platforms/sky130hd/config.mk platforms/*.mk 2>/dev/null | head
echo ===
sed -n '/place_pins/,+8p' scripts/floorplan.tcl | head -30
