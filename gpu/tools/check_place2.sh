#!/bin/bash
L=/home/ywt/gpu-resignoff/logs/gpu_flat_place.log
wc -l "$L"
grep -n "2_1_floorplan\|floorplan.tcl\|Reading\|IFP-\|Tapcell\|PDN\|macro_place\|place_pins\|RSZ-0099\|RSZ-0100" "$L" | tail -15
echo === head tail
sed -n '1,6p' "$L"
echo ...
sed -n "$(( $(wc -l < "$L") - 12 )),$(( $(wc -l < "$L") ))p" "$L"
