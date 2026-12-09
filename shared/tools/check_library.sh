#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a9a1223a8b537fd74a9ff4b48979ec91f86a47811adbbce919307ea790835b9a
ls "$W"
echo ===LIB
tail -50 "$W/library.log" 2>/dev/null
echo ===GREP
grep -n -i 'error\|fatal\|No such\|undefined' "$W/library.log" | tail -15
