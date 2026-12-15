# Auxiliary full gate-level chat check (Verilator zero-delay)

This is a fast functional check of the same final routed netlist
(`../6_final.v.gz`) with the same ROM bank/SRAM/SDRAM models and the frozen
interactive question.  It is **not** the Icarus SDF signoff run; it is used to
prove that the corrected SRAM wrappers execute the full 11-token exchange.

Build (in `/home/ywt/cpu-resignoff/a2/verilator_fixed/`): Verilator 5.032
`--binary -O2 -j 8 -Wno-fatal -Wno-lint -Wno-style -Wno-UNOPTFLAT -Wno-WIDTH
-Wno-CASEINCOMPLETE --top-module tb_sdf` over `cells_timing.v` (functional
bodies, zero-delay), `macro_sim_model.v` (delays stripped), `sdram_model.v`,
the 13 ROM bank models (delays stripped), `6_final.v` and
`tb_verilator2.sv`.  SDRAM init files are `sim_mem_1..4.init` mapped to
`mem.init` and `mem_1..3.init`; `sim_mem.init` is the 17-byte LiteX builder
string and must not be used as SDRAM bank 0.

Result: `STUDENT_CHAT_DONE at cycle 10686632`; status=0 count=11; tokens
`[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`; instructions=6472184,
ibus_bytes=1015872, dbus_bytes=1693676 (matching the RTL run's instruction/
traffic counts; cycles differ by 20 from the RTL testbench counter).
