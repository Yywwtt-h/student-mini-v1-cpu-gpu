#!/bin/bash
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
grep -q '^export GPL_TIMING_DRIVEN' "$C" || printf 'export GPL_TIMING_DRIVEN = 0\n' >> "$C"
tail -3 "$C"
