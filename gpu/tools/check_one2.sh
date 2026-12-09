#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26
ls -la "$W/runs/0000-c0"
echo ===
for f in "$W/runs/0000-c0"/*.json; do echo "-- $f"; cat "$f"; done
echo ===RECORDS
find "$W" -maxdepth 3 -name '*.jsonl' -o -maxdepth 3 -name 'record*' | head
