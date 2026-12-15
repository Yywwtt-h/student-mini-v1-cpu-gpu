#!/bin/bash
set -u
TOOL=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/work/run_native_nano_rtl.py
BOUNDARY=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
IMG=/home/ywt/gpu-resignoff/sources/build/student-mini/selected-native-image/2f4bd781665ca7d91ffb4c45f6c2be5e04a8ae57dd2267a462cb6affd8430e89
LOG=/home/ywt/gpu-resignoff/logs/native-gpu-rtl
mkdir -p "$LOG"
python3 "$TOOL" build --boundary "$BOUNDARY" --functional /home/ywt/gpu-resignoff/native-trunc-base --image-dir "$IMG" --out-root /home/ywt/gpu-resignoff/native-trunc-base-rtl > "$LOG/build-trunc-base.log" 2>&1 &
PB=$!
python3 "$TOOL" build --boundary "$BOUNDARY" --functional /home/ywt/gpu-resignoff/native-trunc-opt --image-dir "$IMG" --out-root /home/ywt/gpu-resignoff/native-trunc-opt-rtl > "$LOG/build-trunc-opt.log" 2>&1 &
PO=$!
wait $PB $PO
WB=$(python3 -c "import json; print(json.load(open('$LOG/build-trunc-base.log'))['work'])")
WO=$(python3 -c "import json; print(json.load(open('$LOG/build-trunc-opt.log'))['work'])")
python3 "$TOOL" run --work "$WB" --image-dir "$IMG" --tag first-base > "$LOG/first-base.log" 2>&1 &
RB=$!
python3 "$TOOL" run --work "$WO" --image-dir "$IMG" --tag first-opt > "$LOG/first-opt.log" 2>&1 &
RO=$!
wait $RB $RO || true
echo "WB=$WB"; echo "WO=$WO"
cat "$LOG/first-base.log" "$LOG/first-opt.log"
echo NATIVE_TRUNC_DONE
