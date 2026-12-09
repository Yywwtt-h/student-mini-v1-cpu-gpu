#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/2044767f55781c48a128df5494ed6098b2c8a697b01c6b1d6c0f45ccb2268c32
grep -n 'error\|Error\|failed\|not found\|undefined' "$W/library.log" | tail -12
echo ===TAIL
tail -20 "$W/library.log"
