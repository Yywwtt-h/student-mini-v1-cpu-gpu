#!/usr/bin/env bash
# Run the compiled A2 gate-level testbench.
#   $1 work directory
#   $2 optional: sdf (default) or zero
set -e
WORK=${1:?work directory}
MODE=${2:-sdf}
cd "$WORK"
rm -f console.out
if [ "$MODE" = zero ]; then
  /opt/iverilog/bin/vvp sim.vvp > sim.log 2>&1 || true
else
  /opt/iverilog/bin/vvp sim.vvp +sdf=6_final_icarus.sdf > sim.log 2>&1 || true
fi
tail -20 sim.log
