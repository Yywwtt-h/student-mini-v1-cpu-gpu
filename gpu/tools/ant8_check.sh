#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== odb files"; ls -l "$W"/*.odb 2>/dev/null
echo "== antenna8.ant"
grep -nE '^Net:|Pin:|Required ratio.*VIOLATED' "$W"/antenna8.ant 2>/dev/null | head -40
echo "== split log"
grep -E 'ANTENNA_SPLIT|ANTENNA_AFTER|ANTENNA_BEFORE|MODE' "$W"/antenna8-split.log 2>/dev/null | tail -8
echo "== drc count"; grep -c '^violation type' "$W"/antenna8.drc 2>/dev/null
