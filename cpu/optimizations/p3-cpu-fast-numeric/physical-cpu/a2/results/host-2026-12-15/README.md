# Host CPU A2 evidence — 2026-12-15

These logs were copied from `/home/ywt/cpu-resignoff/a2/` at the pause point.

## Routed milestones

| Artifact / log | Meaning |
| --- | --- |
| `host-routing-clean-drc-antenna.log` | Earlier x783 layout (SRAM/ROM slit blockages, PDN split) routed with **0 DRC and 0 antenna violations** (all 5 post-DRT antenna repair loops completed); post-route SPEF STA was setup -2.32 ns / hold +0.031 ns, which exposed placement-vs-routed RC mismatch. |
| `wide-rom-place-cts.log` | Placement + CTS log for the wide-ROM layout and 12 SRAM slit blockages. |
| `pinbuf_grt.log`, `pinbuf_route.log`, `pinbuf_finish.log` | Widest current best complete route: wide ROM layout + macro output pin buffers (`insert_macro_buffers.tcl`, 768 buffers on SRAM/ROM outputs except `data_mem_quad*`) + GRT incremental repair + detailed route with **0 DRC** (antenna repair skipped). Actual post-route SPEF: **setup WNS -0.298 ns, hold +0.036 ns, TNS -4.41** (43 violating paths; `final_path_analysis3.log`). |
| `density030_grt.log` | PLACE_DENSITY=0.30 experiment; aborted (repair timing stalled with too many endpoints). |
| `spefeco1.log`, `final_path_analysis4.log` | SPEF-driven repair_design + repair_timing experiment (319 extra buffers); regressed actual routed timing (setup WNS -0.688). |
| `se2.log` | SPEF-driven repair_timing-only experiment (235 resizes, no repair_design buffers); actual routed timing WNS -0.426. |
| `bypass_chains.log`, `bypass1_grt.log`, `bypass1_route.log`, `bypass1_finish.log` | Latest experiment: bypassed 106 serial `wire*` buffers on violating macro-output paths using ODB rewiring. Route completed 0 DRC, but SPEF STA regressed (WNS -0.815, hold -0.009); not the best state. |

## Best preserved host state

`/home/ywt/cpu-resignoff/a2/backup_iter1/` holds the complete routed artifacts of the best
timing result (`wide ROM + pinbuf2 + GRT incremental repair`):
`5_1_grt.odb/.sdc`, `4_cts.odb/.sdc`, `6_final.v/.sdc/.sdf/.spef`.

The active results tree at pause time contains the `bypass1` experiment; restore from
`backup_iter1/` before continuing from the -0.298 ns state.
