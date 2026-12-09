#!/usr/bin/env bash
# Start the resumable A2 timing-closure flow.  Long-running; runs detached.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CHIP=$(cd "$HERE/.." && pwd)
REPO=$(cd "$CHIP/.." && pwd)
SCRIPT="$CHIP/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/scripts/host/cpu_close_timing.sh"

bash "$REPO/shared/tools/chip-guard.sh" cpu
if [ ! -d /home/ywt/cpu-resignoff/a2 ] || [ ! -d /home/ywt/cpu-resignoff/orfs-flow/flow ]; then
  echo "missing /home/ywt/cpu-resignoff/a2 or /home/ywt/cpu-resignoff/orfs-flow/flow; see cpu/STATUS.md" >&2
  exit 1
fi
if [ ! -f "$SCRIPT" ]; then
  echo "missing $SCRIPT" >&2
  exit 1
fi

mkdir -p /home/ywt/cpu-resignoff/a2/logs
setsid nohup bash "$SCRIPT" > /home/ywt/cpu-resignoff/a2/logs/cpu_run.log 2>&1 < /dev/null &
echo "started A2 timing closure (pid $!)"
echo "log: /home/ywt/cpu-resignoff/a2/status.log and /home/ywt/cpu-resignoff/a2/logs/cpu_run.log"
