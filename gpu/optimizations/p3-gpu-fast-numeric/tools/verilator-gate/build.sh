#!/bin/bash
# Rebuild the vgatesim Verilator gate engine from the frozen routed netlists.
# Prerequisites: /home/ywt/gpu-resignoff/gate-replay/netlists/{replay-top,q0..q3}.v
# (replay-top.v corrected by tools/prepare_gate_replay_netlist.py),
# /home/ywt/tools/vortex-tools/verilator, and the Liberty file.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=/home/ywt/gpu-resignoff
V=/home/ywt/tools/vortex-tools/verilator/bin/verilator
OUT=$ROOT/gate-verilator
N=$ROOT/gate-replay/netlists
mkdir -p "$OUT"
python3 "$HERE/gen_models.py"
cp "$HERE/vgatesim.cpp" "$OUT/vgatesim.cpp"
rm -rf "$OUT/obj_dir"
/usr/bin/time -v "$V" --cc --top-module vortex_physical_top -Wno-fatal \
  --x-assign 0 --x-initial 0 --no-timing --output-split 50000 \
  --Mdir "$OUT/obj_dir" \
  "$N/replay-top.v" "$N/q0.v" "$N/q1.v" "$N/q2.v" "$N/q3.v" \
  "$OUT/sky130_cells.v" "$OUT/macros_zero_delay.v" \
  > "$OUT/verilate.log" 2>&1 || exit 1
cp "$OUT/vgatesim.cpp" "$OUT/obj_dir/vgatesim.cpp"
( cd "$OUT/obj_dir" && \
  make -f Vvortex_physical_top.mk -j4 VM_USER_CLASSES=vgatesim \
    libVvortex_physical_top.a libverilated.a > "$OUT/compile-harness.log" 2>&1 && \
  g++ -O2 -o "$OUT/vgatesim" vgatesim.o libVvortex_physical_top.a libverilated.a -pthread )
echo "built $OUT/vgatesim"
sha256sum "$OUT/vgatesim" "$HERE/vgatesim.cpp" "$OUT/sky130_cells.v" "$OUT/macros_zero_delay.v"
