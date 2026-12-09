#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/fb8ddedf16c97b58fda14a0234066acf2e24436a2ba899c74512f2e47fd211f1
grep -n 'CHIP error\|ERROR\|error\|failed\|No device' "$W/library.log" | tail -10
echo ===TAIL
tail -15 "$W/library.log"
