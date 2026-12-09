#!/bin/bash
cd /home/ywt/gpu-resignoff/sources
grep -rn "4200\|4140\|4139\|6800\|7400\|7020" --include=*.py --include=*.tcl --include=*.mk --include=*.json scripts integration ppa 2>/dev/null | grep -v Binary | head -30
