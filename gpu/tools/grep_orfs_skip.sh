#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
grep -rn "SKIP_REPAIR\|repair_design\|SKIP_RESIZE\|SETUP_SLACK_MARGIN" scripts/floorplan.tcl scripts/*.tcl platforms/sky130hd/config.mk Makefile 2>/dev/null | head -20
echo ===
grep -rn "2_1_floorplan\|do-2_1" Makefile | head -10
