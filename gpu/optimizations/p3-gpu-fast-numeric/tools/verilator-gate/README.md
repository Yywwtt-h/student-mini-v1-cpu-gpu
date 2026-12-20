# Verilator-compiled gate netlist replay engine (`vgatesim`)

This directory records the fast gate-level engine used for the full GPU
operator 1000+1000 post-route matrix:

- `gen_models.py` generates functional Verilog models for the 228
  `sky130_fd_sc_hd` cell types from the Liberty truth tables, and rewrites the
  six OpenRAM behavioural macro models as zero-delay models with the same
  cycle semantics as `gatesim_eq4` / the RTL Verilator trace (posedge input
  capture, negedge access, read-before-write on same-edge port-0 write /
  port-1 read, held dout, zero-initialized memory).
- `vgatesim.cpp` is the Verilator harness: it reads the same port trace format
  and `--begin/--check-from/--qualify/--mismatch-log` options as
  `tools/gatesim_eq4`, drives clock-low/input/eval and clock-high/eval per
  cycle, compares every qualified output bit and writes `gatesim.json`.
- `sky130_cells.v` and `macros_zero_delay.v` are the generated model files
  copied here for inspection; `build-receipt.json` stores the netlist/model/
  binary SHA-256s and validation rows.
- `build.sh` reproduces the Verilator + C++ build from the frozen routed
  netlists in `/home/ywt/gpu-resignoff/gate-replay/netlists` (corrected
  `replay-top.v` from `tools/prepare_gate_replay_netlist.py`).

Validation (raw evidence in `gpu/evidence/raw/gate-replay/verilator-engine/`):
`vgatesim` checked opt ordinals 0 (102,868 cycles), 290 (30,906, dma-error,
also cross-checked with `gatesim_eq4`), 620 (dma-error), 950 (dma-error), and
base ordinal 0 (108,003 cycles) with **0 mismatched cycles** on every case.
The full matrix uses the same binary (`vgatesim` SHA-256 in
`build-receipt.json`).
