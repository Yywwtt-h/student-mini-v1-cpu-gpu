#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== antenna7.ant"
grep -nE '^Net:|Pin:|Partial area ratio|Required ratio.*VIOLATED' "$W"/antenna7.ant 2>/dev/null | head -50
echo "== drc count"; grep -c '^violation type' "$W"/antenna7.drc 2>/dev/null
echo "== upsize log tail"; grep -E 'UPSIZE|ANTENNA_SPLIT|ANTENNA_AFTER' "$W"/antenna7-upsize.log 2>/dev/null | tail -10
