#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26
ls "$W"/*.jsonl 2>/dev/null
for f in "$W"/*.jsonl; do echo "=== $f"; head -3 "$f"; done
echo ===C0T
head -20 "$W/runs/0000-c0/transcript.log" 2>/dev/null
echo ===PERF
grep -n '^PERF' "$W/runs/0000-c0/transcript.log" "$W/runs/0000-c4/transcript.log" "$W/runs/0000-c7/transcript.log" 2>/dev/null | head -20
