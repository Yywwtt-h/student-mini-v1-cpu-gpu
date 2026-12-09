#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/847a82e7c41ba5a0917124b7eef054818d8858637dd67e4c6379513b63f6f124
grep -n -i 'error\|fatal\|No such\|undefined reference\|cannot find' "$W/library.log" | tail -15
echo ===TAIL
tail -25 "$W/library.log"
