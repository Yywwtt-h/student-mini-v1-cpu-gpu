#!/bin/bash
D=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/f9e737f1d1514936801054bc520d8fa2cc3aa06a1c512d0b5cd1343b79806db8
cat "$D/partition.log"
echo === completion
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/show_keys.py "$D/completion.json"
echo === files
ls -l "$D"
