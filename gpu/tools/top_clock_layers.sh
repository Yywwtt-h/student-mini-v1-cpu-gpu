#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
echo "== platform layer vars"
grep -nE 'ROUTING_LAYER|CLOCK' "$FLOW/platforms/sky130hd/config.mk" 2>/dev/null | head -20
echo "== global_route set_routing_layers"
grep -n 'set_routing_layers\|MIN_ROUTING\|MAX_ROUTING\|CLOCK_ROUTING' "$FLOW/scripts/global_route.tcl" | head
echo "== top config layer vars"
grep -nE 'ROUTING_LAYER|CLOCK' /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-top-v1/config.mk
echo "== grt log tail before crash"
L=$FLOW/logs/sky130hd/vortex_physical_top/student-mini-gpu-final-c792b6f5d8adb6d0
grep -nE 'set_routing_layers|routing layers|clkpin|GRT-00|Final congestion' "$L/5_1_grt.log" 2>/dev/null | tail -20
