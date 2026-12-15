# CPU A2 routed closure — 2026-12-16

This directory records the final routed CPU A2 state after timing, DRC, and
antenna closure on the wide-ROM / 15-SRAM-macro floorplan.

## Final sign-off snapshot

All numbers below are from the final routed database (`eco3_routed.odb`,
preserved on host as `/home/ywt/cpu-resignoff/a2/backup_final/5_2_route.odb`)
and its OpenSTA SPEF extraction.

| Check | Result | Evidence |
|---|---:|---|
| Setup WNS (routed SPEF) | **+0.0284146 ns** | `eco3_sta.log` |
| Setup TNS | **0.0 ns** | `eco3_sta.log` |
| Setup violating endpoints | **0** | `eco3_sta.log` |
| Hold WNS (routed SPEF) | **+0.1186369 ns** | `eco3_sta.log` |
| Hold TNS | **0.0 ns** | `eco3_sta.log` |
| Detailed-route DRC | **0 violations** | `eco3_route.log` (`Number of violations = 0`) |
| Antenna | **0 net / 0 pin violations** | `final_check_antenna.log`, `eco3_route.log` (`ANT_RC=0`) |
| Final design area | 8,191,941 um^2 (29% utilization) | `eco3_finish.log` |

The final 6_report finish step writes SPEF/SDF/netlist/DEF/SDC successfully;
the only make error is the subsequent GDS merge target, because the host has
no KLayout/ROM-bank GDS.  The raw final artifacts remain on host at
`/home/ywt/cpu-resignoff/a2/backup_final/`; compressed copies are in this
directory (`6_final.v.gz`, `6_final.sdf.gz`, `6_final.spef.gz`,
`6_final.def.gz`, and raw `6_final.sdc`).

## Closure sequence

1. **Baseline restore**: restored `/home/ywt/cpu-resignoff/a2/backup_iter1/`
   (setup -0.298 ns, hold +0.036 ns, 0 DRC, antenna repair skipped) and
   regenerated its detailed-route database; SPEF STA matched the backup values.
2. **ECO1** (`eco_apply_1.tcl`): removed 106 alternating `wire*` repeater
   stages on critical macro `dout1` paths; upsized 43 weak drive cells on the
   shared cache/fetch/tag/ROM/output paths; split high-fanout ROM bank06
   address nets with 7 local buf16 branches.  229 nets were ripped up/rerouted
   with 0 DRC; routed setup became -0.060 ns with one violating endpoint and
   hold +0.035 ns.
3. **ECO2** (`eco_apply_2.tcl`): upsized 10 cells on the remaining cache
   bank0 `dout1[20]` path; 24 nets rerouted with 0 DRC; routed timing became
   setup +0.035 ns / hold +0.035 ns before antenna repair.
4. **Antenna repair**: `repair_antennas sky130_fd_sc_hd__diode_2` inserted
   2156 + 123 + 26 antenna diodes (and jumpers) over three repair rounds.
   Affected nets were rerouted in subsets; the final 24-net round was routed
   without stale guides to converge to 0 DRC / 0 antenna.  Preserving guides
   in the earlier rounds kept hold positive (the guide-free full-affected-net
   experiment caused -0.537 ns hold, so it was rejected).
5. **ECO3** (`eco_apply_3.tcl`): after antenna repair, 6 setup endpoints
   remained negative (ROM builder_grant paths and `data_mem_quad0` write-data
   outputs).  Upsized 53 weak drive cells across those paths and
   near-critical SRAM/cache paths; 134 nets rerouted with 0 DRC, antenna
   remained 0; final routed setup WNS +0.0284 ns, hold +0.1186 ns.

## Icarus SDF verification

`scripts/build_sdf_sim.py` was updated to include the 13 behavioral ROM bank
models required by the regenerated A2 netlist, and `adapt_sdf_for_icarus.py`
now also drops the ROM macro CELL entries (their behavioral models have no
specify paths).  The final raw netlist/SDF compiled in
`/home/ywt/cpu-resignoff/a2/sim_final/` with Icarus 14 (`-g2012 -gspecify`).

Annotation audit (`verify_sdf_sim.py`, console empty check):

- timing standard-cell instances: **42,434**
- annotated: **42,434**
- unannotated: **0**
- zero-arc: **0**
- excluded modeled/constant instances: **67** (15 SRAM macros modeled
  explicitly in `macro_sim_model.v` with the macro liberty delay; 52
  `sky130_fd_sc_hd__conb_1` constant tie cells have no timing arcs; the 13
  ROM banks are behavioral models).

The full 11-token Icarus SDF chat run was started on the final netlist/SDF
in `/home/ywt/cpu-resignoff/a2/sim_final/` (`sim.vvp`, `sim.log`,
`console.out`).  Icarus SDF throughput is far below RTL speed; the run is
expected to take many hours and is monitored separately.  Token correctness
and timing violation counts will be finalized when the run produces
`STUDENT_CHAT_DONE`.

## Reproduced host scripts

Copied to `scripts/host/`:

- `eco_apply_1.tcl`, `eco_apply_2.tcl`, `eco_apply_3.tcl`
- `ant_repair_round.tcl`, `ant_route_generic.tcl`,
  `ant_route_generic_noguide.tcl`, `ant_collect_generic.tcl`,
  `diff_pos_generic.py`
- `sta_report.tcl`, `check_antenna.tcl`, `run_finish_db.sh`
