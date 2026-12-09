#!/usr/bin/env bash
set -e
PDK=/home/ywt/cpu-resignoff/mini/pdk/skywater-pdk-libs-sky130_fd_sc_hd-main
OUT=/home/ywt/cpu-resignoff/mini/physical-cpu
WORK=/home/ywt/cpu-resignoff/mini/gate-work
rm -rf "$WORK"
mkdir -p "$WORK"
cp /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/rtl/phys_tb.sv "$WORK/"
cp /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/rtl/phys_tb.cpp "$WORK/"
cp "$OUT/sdram_model.v" "$WORK/"
cp /home/ywt/cpu-resignoff/mini/chat-work/soc/gateware/sim_mem.init "$WORK/mem.init"
cp /home/ywt/cpu-resignoff/mini/chat-work/soc/gateware/sim_mem_1.init "$WORK/mem_1.init"
cp /home/ywt/cpu-resignoff/mini/chat-work/soc/gateware/sim_mem_2.init "$WORK/mem_2.init"
cp /home/ywt/cpu-resignoff/mini/chat-work/soc/gateware/sim_mem_3.init "$WORK/mem_3.init"
INC=""
for d in $(find "$PDK/cells" -mindepth 1 -maxdepth 1 -type d); do INC="$INC -I$d"; done
for d in $(find "$PDK/models" -mindepth 1 -maxdepth 1 -type d); do INC="$INC -I$d"; done
cd "$WORK"
verilator --cc --exe --build -O2 -j 2 \
  -Wno-fatal -Wno-lint -Wno-style -Wno-UNOPTFLAT -Wno-WIDTH -Wno-CASEINCOMPLETE \
  --top-module phys_tb $INC \
  -f "$OUT/cells_func.f" \
  "$OUT/top/6_final.v" \
  $(for f in "$OUT"/rom-bank-*/6_final.v; do printf '%s ' "$f"; done) \
  "$OUT/models/vortex_sp_32x1024_w4.v" \
  sdram_model.v phys_tb.sv phys_tb.cpp \
  --Mdir obj_phys -o phys_tb 2>&1 | tail -50
