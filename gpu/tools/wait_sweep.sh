#!/bin/bash
for i in $(seq 1 180); do
  if grep -q SWEEP_DONE /home/ywt/gpu-resignoff/logs/openram_wpr_sweep.log 2>/dev/null; then
    echo SWEEP_DONE; grep -n 'wpr=\|SUCCESS\|ERROR: file signal_escape\|ERROR: file magic' /home/ywt/gpu-resignoff/logs/openram_wpr_sweep.log | tail -12; exit 0
  fi
  sleep 5
done
echo SWEEP_TIMEOUT
grep -n 'wpr=\|SUCCESS\|ERROR' /home/ywt/gpu-resignoff/logs/openram_wpr_sweep.log | tail -12
exit 2
