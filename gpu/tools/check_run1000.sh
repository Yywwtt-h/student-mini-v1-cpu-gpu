#!/bin/bash
tail -6 /home/ywt/gpu-resignoff/logs/run_1000.log
echo ===SHARDS
for f in /home/ywt/gpu-resignoff/logs/run_shard*.log; do
  echo "-- $f"
  tail -2 "$f"
done
echo ===DIRS
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26/runs | wc -l
