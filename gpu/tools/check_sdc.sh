#!/bin/bash
F=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/q0_LL/constraint.sdc
echo "lines: $(grep -cE 'set_(input|output)_delay' "$F")"
grep -E 'set_(input|output)_delay' "$F" | awk '{print $2}' | sort -n | head -3
echo ...
grep -E 'set_(input|output)_delay' "$F" | awk '{print $2}' | sort -n | tail -3
