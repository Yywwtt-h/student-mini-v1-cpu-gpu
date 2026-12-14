#!/bin/bash
set -x
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/fullchip-sta
mkdir -p "$OUT"
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/top-est/fullchip.rpt "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/top-est/sta-est.log "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/top-est/top.v "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-top-v1/config.mk "$OUT/" 2>/dev/null
cp -f /home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/c792b6f5d8adb6d04dcfd013dfa9dcc56954cdebec945adf809b3d2483dc6ed5/make.log "$OUT/top-make.log" 2>/dev/null
sed -n '1,141p' /home/ywt/gpu-resignoff/sources/build/student-mini/top-est/fullchip.rpt > "$OUT/worst-path.txt" 2>/dev/null
ls -l "$OUT"
