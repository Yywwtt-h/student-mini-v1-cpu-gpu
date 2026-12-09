#!/bin/bash
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/show_status.py \
  /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json \
  /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/completion.json
echo === keys
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/show_keys.py \
  /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json
echo === place
tail -3 /home/ywt/gpu-resignoff/logs/gpu_flat_place.log
