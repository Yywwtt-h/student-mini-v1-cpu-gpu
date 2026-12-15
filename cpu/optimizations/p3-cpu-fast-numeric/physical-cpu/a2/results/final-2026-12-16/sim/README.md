# Final A2 Icarus SDF verification

- Netlist/SDF source: `../6_final.v.gz`, `../6_final.sdf.gz` (raw copies in
  `/home/ywt/cpu-resignoff/a2/backup_final/`).
- Build work dir on host: `/home/ywt/cpu-resignoff/a2/sim_final/`.
- Compile: Icarus 14 `/opt/iverilog/bin/iverilog -g2012 -gspecify` with
  `cells_timing.v`, macro/SDRAM models, 13 behavioral ROM bank models,
  routed netlist and `tb_sdf.sv`; see `sim_final_build.log` / `compile.log`.
- Simulator SDF adaptation: OpenSTA SDF drops timing checks/interconnect and
  macro CELL entries (SRAM + ROM); the macro simulation models apply SRAM
  liberty delay explicitly and ROM banks are behavioral synchronous models.
- Annotation audit (`sdf_annotation_check.json`):
  - timing standard-cell instances: 42,434
  - annotated: 42,434
  - unannotated: 0
  - zero-arc: 0
  - SDF CELL entries: 42,434
  - excluded modeled/constant instances: 67 (15 SRAM macros, 52 `conb_1` tie
    cells; 13 ROM banks are behavioral models outside the sky130-cell regex)
- Full chat run:
  - command in `/home/ywt/cpu-resignoff/a2/sim_final/`:
    `/opt/iverilog/bin/vvp sim.vvp +sdf=6_final_icarus.sdf`
  - started 2026-12-16 with line-buffered stdout (`sim.log`), console bytes
    in `console.out`.
  - `sim.log` has `QUESTION_LEN=12` and no SDF annotation errors; the run is
    expected to take many hours because Icarus applies SDF per-cell delays to
    all ~9.66M cycles. Final token/timing-violation verification is pending
    completion and will be appended to this record.
