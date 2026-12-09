#!/bin/bash
for i in $(seq 1 240); do
  if grep -q RUN_FAULT_SHARDS_DONE /home/ywt/gpu-resignoff/logs/run_1000_fault.log 2>/dev/null; then
    echo FAULT_RUN_DONE; tail -3 /home/ywt/gpu-resignoff/logs/run_1000_fault.log; exit 0
  fi
  sleep 5
done
echo FAULT_RUN_TIMEOUT
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/runs | wc -l
exit 2
