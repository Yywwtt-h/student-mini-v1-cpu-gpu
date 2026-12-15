#!/bin/bash
set -u
TRACE=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-activity-rtl/f231087e2bb7fadca28b607d015e23c5d09dd23ad297c85a658b36b26658726f/runs
OUT=/home/ywt/gpu-resignoff/gate-replay
TOOL=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/work/gate_replay_test.py
python3 "$TOOL" "$TRACE/0000-c0/port-trace.txt" "$OUT/replay-p1-0000" > "$OUT/replay-p1-0000.log" 2>&1 &
P1=$!
python3 "$TOOL" "$TRACE/0330-c0/port-trace.txt" "$OUT/replay-p2-0330" > "$OUT/replay-p2-0330.log" 2>&1 &
P2=$!
wait $P1 $P2 || true
echo GATE_REP_DONE
