#!/bin/bash
cd /home/ywt/gpu-resignoff/sources
grep -rn "perimeter_pins\|power_grid\|route_supplies" --include=*.py --include=*.yaml --include=*.mk --include=*.sh . 2>/dev/null | grep -v build/ | head -20
echo ===
grep -rln "perimeter_pins" build/openram 2>/dev/null | head
