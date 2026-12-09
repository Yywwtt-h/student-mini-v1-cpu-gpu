#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/57eeb442ed429aaf3c932203b2c50f37624eac8076a818e6b3100ac8a3063e0f
grep -n 'ld.bfd\|error\|undefined reference' "$W/library.log" | tail -6
