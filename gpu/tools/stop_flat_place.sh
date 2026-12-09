#!/bin/bash
# Stop the flat floorplan repair that is sizing 50k endpoints against wire-load models.
pkill -f 'flow/scripts/floorplan.tcl' 2>/dev/null
pkill -f 'make floorplan place' 2>/dev/null
sleep 3
pgrep -af 'floorplan.tcl|gpu_flat_place' | grep -v grep || true
echo STOPPED
