#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/c792b6f5d8adb6d04dcfd013dfa9dcc56954cdebec945adf809b3d2483dc6ed5
echo "== make.log tail"
tail -40 "$W/make.log" 2>/dev/null
echo "== config variant"
grep -E 'DESIGN_NAME|FLOW_VARIANT|PLATFORM' "$W/config.mk" 2>/dev/null | head
ls -l "$W"
