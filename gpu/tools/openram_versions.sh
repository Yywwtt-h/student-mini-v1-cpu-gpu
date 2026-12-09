#!/bin/bash
cd /home/ywt/src/OpenRAM
git log --oneline -3 2>/dev/null
cat VERSION 2>/dev/null
echo ===
grep -n 'route_supplies' compiler/options.py | head -3
echo === 1250
cd /home/ywt/src/OpenRAM-1.2.50
git log --oneline -3 2>/dev/null
cat VERSION
