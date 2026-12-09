#!/bin/bash
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
grep -q '^export PLACE_PINS_ARGS' "$C" || {
  printf 'export PLACE_PINS_ARGS = -exclude top:* -exclude bottom:*\n' >> "$C"
}
tail -3 "$C"
echo === progress
tail -4 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
ls /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/ | tail
