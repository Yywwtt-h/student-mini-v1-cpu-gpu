#!/bin/bash
C=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
grep -q '^export GPL_ROUTABILITY_DRIVEN' "$C" || printf 'export GPL_ROUTABILITY_DRIVEN = 0\n' >> "$C"
tail -4 "$C"
