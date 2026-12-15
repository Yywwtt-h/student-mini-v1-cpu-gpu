#!/bin/bash
set -u
TOOL=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/work/run_native_nano_rtl.py
BASE=/home/ywt/gpu-resignoff/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb
OPT=/home/ywt/gpu-resignoff/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9
ROOT=/home/ywt/gpu-resignoff/sources/build/student-mini/selected-native-image
LOG=/home/ywt/gpu-resignoff/logs/native-gpu-rtl
mkdir -p "$LOG"
run() {
  local w=$1 tag=$2 img=$3
  python3 "$TOOL" run --work "$w" --image-dir "$ROOT/$img" --tag "$tag" > "$LOG/$tag.log" 2>&1
}
run "$BASE" base-0a7 0a7fb585f83b22a93e9bb9aa61b5583d1c0b2c44d82b9638aefc7a4af7838175 &
run "$OPT" opt-0a7 0a7fb585f83b22a93e9bb9aa61b5583d1c0b2c44d82b9638aefc7a4af7838175 &
run "$BASE" base-823 82311220bf7fb0baa0b3dfcb15a21387fc68e9e81f6cd56598f00ded097d9fdf &
run "$OPT" opt-823 82311220bf7fb0baa0b3dfcb15a21387fc68e9e81f6cd56598f00ded097d9fdf &
run "$BASE" base-bc1 bc17655f548d82a3d211f400968e303c6c304c99ce3243e097fcb1069d11fd91 &
run "$OPT" opt-bc1 bc17655f548d82a3d211f400968e303c6c304c99ce3243e097fcb1069d11fd91 &
wait
echo NATIVE_MATRIX_DONE
