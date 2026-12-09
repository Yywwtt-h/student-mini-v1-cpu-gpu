#!/usr/bin/env bash
# Wait for the GPU block flows to be idle, then launch the CPU timing-closure
# run once.  Idempotent: safe to run every few minutes from an automation.
set +e
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=/home/ywt/cpu-resignoff/a2
LOG=$ROOT/guard.log
STATE=$ROOT/guard_state
mkdir -p "$ROOT"
now=$(date +%s)

gpu=$(pgrep -af 'vortex_physical_top|gpu_block_run\.py|student-mini-gpu-block' 2>/dev/null | grep -v gpu_guard | wc -l)
if [ "$gpu" -gt 0 ]; then
  echo "gpu_active $now" > "$STATE"
  echo "$(date +%H:%M) gpu active ($gpu)" >> "$LOG"
  exit 0
fi

if grep -q '^idle_since' "$STATE" 2>/dev/null; then
  since=$(awk '{print $2}' "$STATE")
else
  echo "idle_since $now" > "$STATE"
  since=$now
fi
idle_for=$((now - since))

if pgrep -f 'cpu_close_timing\.sh' >/dev/null 2>&1; then
  echo "$(date +%H:%M) cpu flow running" >> "$LOG"
  exit 0
fi
if [ -f "$ROOT/DONE" ]; then
  echo "$(date +%H:%M) cpu flow done" >> "$LOG"
  exit 0
fi

avail=$(free -g | awk '/^Mem:/{print $7}')
if [ "${avail:-0}" -lt 4 ]; then
  echo "$(date +%H:%M) gpu idle but only ${avail}GiB free, waiting" >> "$LOG"
  exit 0
fi

START=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/cpu/scripts/start-a2.sh
if [ "$idle_for" -ge 1800 ]; then
  if [ ! -f "$START" ]; then
    echo "$(date +%H:%M) missing $START" >> "$LOG"
    exit 1
  fi
  echo "$(date +%H:%M) gpu idle ${idle_for}s, starting CPU timing closure" >> "$LOG"
  # start-a2.sh runs shared/tools/chip-guard.sh itself (duplicate/memory checks).
  setsid nohup bash "$START" > "$ROOT/cpu_start.log" 2>&1 < /dev/null &
  echo "started $now" > "$STATE"
fi
exit 0
