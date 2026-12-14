#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q1_LR
echo "== antbuf.ant violations"
grep -nE '^Net:|Pin:|Layer: met3|Partial area ratio|Required ratio' "$W"/antbuf.ant 2>/dev/null | sed -n '1,60p'
