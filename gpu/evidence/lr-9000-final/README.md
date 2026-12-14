# LR (q1) — final block result after the macro-view fix

2026-12-13.  All numbers from the guarded ORFS block flow + `gpu_accept_block.py`.

## Physical sign-off of the routed block

| item | value |
|---|---|
| detailed-route DRC | **0** |
| antenna | **2 nets / 2 pins** (residual, see below) |
| finish / PSM | PASS: VDD all shapes connected (IR 0.16 %), VSS all shapes connected (IR 0.18 %) |
| abstract | `vortex_physical_top_q1.lef`, `vortex_physical_top_q1_typ.lib` |
| block-budget setup WS | −9.216 ns (boundary-budget number; real sign-off is full-chip STA) |
| block-budget hold WS | +0.283 ns |
| die / utilization | 4426.12 x 4426.12 um, 21 % |

## What made DRC=0 possible

1. **Boundary-only met3 pin tabs** on the OpenRAM macros (original internal pin shapes removed,
   which previously made detailed route escape through the macro's own met2 obstruction).
2. **OBS fragmentation**: FastRoute only blocks the first/last gcell column of a wide obstruction
   (`FastRoute.cpp addVerticalAdjustments`), so OpenRAM's single giant met2 OBS let met2 nets tunnel
   through the macro. Fragmented into <=1 um strips (physically identical) the macro blocks fully.
   See `gpu/evidence/obs-fragmentation-fix.md`.

Result: the five `g_data_slice[0].macro_rdata` met2 shorts disappeared; guide goes around the macro.

## Residual antenna (2 nets, documented)

Two nets keep a met3 side-area violation after 11 repair rounds:
`net50176` (`...data_out_r[407]$_DFFE_PP_/D`, `edfxtp_1`) and a split-buffer input on `net13378`.
Both are **long met3 runs** created by the GP-only placement (21 % utilization, cells far apart);
`edfxtp` has no larger drive (`_1` only) and the checker refuses extra diodes on a net that already
has one. This is a placement/netlist-density artifact, not the macro view. The frozen flow used a
resized, denser flat netlist and did not have these wires.

Accepted through `gpu_accept_block.py --allow-known-gaps`: the accept record sets
`signoff_gate_override = {drc:0, antenna_nets:2}` and never claims antenna 0.

## Files

`6_final.v`, `6_final.spef`, `6_final.sdc`, `vortex_physical_top_q1.lef`, `..._typ.lib`,
`5_2_route.odb`, `5_2_route.json`, `6_report.json`, `accept.json`, `antenna.json`.
