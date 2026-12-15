#!/bin/bash
set -e
S=/home/ywt/gpu-resignoff/sources
G=/home/ywt/gpu-resignoff/gate-replay
N=$G/netlists
LIB=/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
g++ -O2 -std=c++17 -o "$G/gatesim" "$S/tools/gatesim/gatesim.cpp"
python3 "$S/scripts/student_mini_gatesim.py" compile --liberty "$LIB" \
  --netlist "$N/replay-top.v" --top vortex_physical_top --out "$G/program" \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_sp_32x256_w1/vortex_sp_32x256_w1.v \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_sp_32x512_w4/vortex_sp_32x512_w4.v \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_sp_32x1024_w4/vortex_sp_32x1024_w4.v \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_sp_64x128_w8/vortex_sp_64x128_w8.v \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_sp_128x128_w16/vortex_sp_128x128_w16.v \
  --macro-model /home/ywt/gpu-resignoff/openram/out/vortex_dp_80x64_w4/vortex_dp_80x64_w4.v \
  --module-netlist vortex_physical_top_q0="$N/q0.v" \
  --module-netlist vortex_physical_top_q1="$N/q1.v" \
  --module-netlist vortex_physical_top_q2="$N/q2.v" \
  --module-netlist vortex_physical_top_q3="$N/q3.v"
echo GATE_COMPILE_DONE
