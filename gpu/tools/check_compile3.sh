#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/dec19ffcf0f7114dce624fcb002b3a10f2930d05cfb1af20899e8627e61a9908
tail -40 "$W/compile.log" 2>/dev/null
echo ===GREP
grep -n -i 'error\|fatal\|not found' "$W/compile.log" | tail -10
