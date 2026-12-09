#!/bin/bash
cd /home/ywt/gpu-resignoff/sources
grep -rln "PLATFORM_PHYSICAL_ROUTE_STAGE_PASS" --include=*.py --include=*.tcl --include=*.mk scripts integration ppa | head -20
echo ===
grep -rn "PLATFORM_PHYSICAL_ROUTE_STAGE_PASS" --include=*.py scripts | head -20
