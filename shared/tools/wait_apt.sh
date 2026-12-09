#!/bin/bash
for i in $(seq 1 120); do
  if ! pgrep -x apt-get >/dev/null 2>&1; then echo APT_DONE; exit 0; fi
  sleep 5
done
echo APT_STILL_RUNNING
exit 1
