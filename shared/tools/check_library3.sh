#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a93a4081ca79ca88278709cda31b91812c5dc9bfeecd85ea9cde8ad28ce7d98f
grep -n -i 'error\|fatal\|No such\|undefined reference\|cannot find' "$W/library.log" | tail -8
echo ===TAIL
tail -12 "$W/library.log"
