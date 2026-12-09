#!/bin/bash
cd /home/ywt/gpu-resignoff
grep -rn "SHAPE ABUTMENT\|USE POWER\|route_supplies\|perimeter_pins" --include=*.py openram 2>/dev/null | grep -v '/out/' | head -20
echo === find openram src
ls openram 2>/dev/null | head
find / -maxdepth 4 -name 'lef.py' -path '*openram*' 2>/dev/null | head
