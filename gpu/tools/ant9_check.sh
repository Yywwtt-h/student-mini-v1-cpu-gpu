#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== antenna9.ant violations"
grep -nE '^Net:|Pin:|^    Layer:|Partial area ratio|Required ratio' "$W"/antenna9.ant 2>/dev/null | head -80
echo "== upsize log"
grep -E 'UPSIZE|ANTENNA_AFTER' "$W"/antenna9-upsize.log 2>/dev/null | tail -8
echo "== drc"; grep -c '^violation type' "$W"/antenna9.drc 2>/dev/null
