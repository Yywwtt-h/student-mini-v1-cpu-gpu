#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/fb0b02dedd618267d9a91ba2edab2a07c03aa7b01456ba8e94b7bcda90be4121
ls "$W"
echo ===COMPILE
tail -60 "$W/compile.log" 2>/dev/null
echo ===LIBRARY
tail -30 "$W/library.log" 2>/dev/null
