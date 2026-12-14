#!/bin/bash
ROOT=/home/ywt/gpu-resignoff/sources
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
L=$FLOW/logs/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0
echo "== set_routing_layers in integrations"
grep -rn 'set_routing_layers' "$ROOT"/integration/student-mini/*.tcl 2>/dev/null
echo "== top clock pin buffers"
sed -n '1,80p' "$ROOT/integration/student-mini/gpu_top_clock_pin_buffers.tcl"
echo "== grt log routing layer lines"
grep -nE 'routing layer|set_routing|MIN_ROUTING|MAX_ROUTING|clock layer|met5|GRT-00' "$L/5_1_grt.log" 2>/dev/null | head -30
echo "== config MIN/MAX"
grep -nE 'MIN_ROUTING|MAX_ROUTING' "$ROOT"/build/student-mini/gpu-top-v1/config.mk
