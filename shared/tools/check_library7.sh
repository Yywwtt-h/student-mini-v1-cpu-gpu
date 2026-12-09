#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/cda9f8bf504220c0c21d35abf13b9a8e6666513cb1d75c475e8a9c2b702e972b
grep -n 'ld.bfd\|error\|undefined reference' "$W/library.log" | tail -8
