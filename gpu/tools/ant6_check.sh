#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
ls -l "$W"/antenna6.ant "$W"/antenna6.drc 2>/dev/null
echo "== antenna6.ant violations"
grep -nE '^Net:|Pin:|Partial area ratio|Required ratio.*VIOLATED' "$W"/antenna6.ant 2>/dev/null | head -60
echo "== antenna6.drc count"
grep -c '^violation type' "$W"/antenna6.drc 2>/dev/null
echo "== state"
cat "$W"/antenna.json 2>/dev/null
