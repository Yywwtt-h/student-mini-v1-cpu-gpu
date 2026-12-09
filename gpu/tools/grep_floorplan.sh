#!/bin/bash
cd /home/ywt/src/orfs-clean-aabf2a/flow
grep -n "repair\|estimate_parasitics\|rsz" scripts/floorplan.tcl | head -20
echo === flowsh
sed -n '1,60p' scripts/floorplan.tcl
