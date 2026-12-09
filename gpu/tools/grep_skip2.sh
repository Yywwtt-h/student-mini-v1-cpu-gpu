#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
grep -rn "SKIP_INCREMENTAL_REPAIR\|REMOVE_ABC_BUFFERS\|SKIP_CTS_REPAIR_TIMING" scripts/*.tcl platforms/sky130hd/config.mk Makefile | head -20
echo === defaults
grep -rn "REMOVE_ABC_BUFFERS\|SKIP_INCREMENTAL_REPAIR" ../flow/Makefile platforms/*.mk 2>/dev/null | head
echo === print
make -s print-REMOVE_ABC_BUFFERS DESIGN_CONFIG=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk COURSE_ROOT=/home/ywt/gpu-resignoff/sources 2>/dev/null
