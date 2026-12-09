#!/bin/bash
for i in $(seq 1 180); do
  if grep -q "FETCH_ALL_DONE" /home/ywt/src/fetch_all.log 2>/dev/null; then
    tail -5 /home/ywt/src/fetch_all.log
    exit 0
  fi
  if ! pgrep -f fetch_all.sh >/dev/null 2>&1; then
    echo "FETCH_ALL_STOPPED"
    tail -20 /home/ywt/src/fetch_all.log
    exit 1
  fi
  sleep 5
done
echo "FETCH_ALL_TIMEOUT"
tail -5 /home/ywt/src/fetch_all.log
exit 2
