#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/2bdcd43a56aa2715e79a0a8ab5bb1c408fe067d6f1005f951b790206c679747e
grep -n -i 'error\|fatal\|No such\|undefined reference\|cannot find' "$W/library.log" | tail -8
echo ===TAIL
tail -10 "$W/library.log"
