#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/49ccc2c42ecf09d67d671dbb776f39fa457296729aa3c89025768a175e339d89
grep -n -i 'error\|fatal\|No such\|undefined reference\|cannot find' "$W/library.log" | tail -8
