#!/usr/bin/env bash
# Stop only CPU-side processes.  Does not touch GPU flow or the GPU ORFS tree.
set -uo pipefail

pkill -TERM -f 'cpu_close_timing\.sh' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/orfs-flow/flow/scripts' 2>/dev/null
pkill -TERM -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
pkill -TERM -f 'orfs-cpu' 2>/dev/null
sleep 3
pkill -KILL -f 'cpu_close_timing\.sh' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/a2' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/orfs-flow/flow/scripts' 2>/dev/null
pkill -KILL -f '/home/ywt/cpu-resignoff/mini/a2' 2>/dev/null
pkill -KILL -f 'orfs-cpu' 2>/dev/null

# CPU work may run in podman; stop only containers whose name looks CPU/A2/ORFS.
if command -v podman >/dev/null 2>&1; then
  for id in $(podman ps --format '{{.ID}} {{.Names}}' 2>/dev/null | awk 'tolower($0) ~ /(^| )(a2|cpu|orfs)/ {print $1}'); do
    podman kill "$id" 2>/dev/null || true
  done
fi

echo "== remaining CPU processes =="
pgrep -af 'cpu_close_timing\.sh|cpu-resignoff|orfs-flow|mini/a2|orfs-cpu' 2>/dev/null | grep -v 'cpu/scripts/stop' || echo '(none)'
free -g | head -2
