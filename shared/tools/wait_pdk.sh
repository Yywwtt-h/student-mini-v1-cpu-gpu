#!/bin/bash
for i in $(seq 1 360); do
  if grep -q BUILD_PDK2_DONE /home/ywt/gpu-resignoff/logs/build_pdk2.log 2>/dev/null; then
    echo PDK_DONE; tail -5 /home/ywt/gpu-resignoff/logs/build_pdk2.log; exit 0
  fi
  if ! pgrep -f build_pdk2.sh >/dev/null 2>&1; then
    echo PDK_STOPPED; tail -20 /home/ywt/gpu-resignoff/logs/build_pdk2.log; exit 1
  fi
  sleep 5
done
echo PDK_TIMEOUT; tail -5 /home/ywt/gpu-resignoff/logs/build_pdk2.log; exit 2
