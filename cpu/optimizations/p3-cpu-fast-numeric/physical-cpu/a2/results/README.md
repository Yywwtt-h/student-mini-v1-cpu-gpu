# A2 results

All artifacts here belong to the new `p3-fast-numeric` A2 implementation; the
baseline `main` tree is unchanged.

## State (2026-12-09)

| Stage | State | Evidence |
| --- | --- | --- |
| 13 ROM bank macros (500x500, 1024x32 each) | routed, LEF/LIB/GDS written | `/home/ywt/cpu-resignoff/mini/a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_NN/qNN/` |
| ROM content | 13 banks swept at gate level, 0 errors; words == `sim_rom.init` | `../scripts/split_rom_banks.py`, bank testbenches |
| top synthesis (15 SRAM + 13 ROM macros) | pass | `a2s512rb/1_2_yosys.v` |
| floorplan + PDN (28 macros) | pass, 13 s / 0.9 GB | `a2s512rb/2_4_floorplan_pdn.odb` |
| global + detailed placement | pass | `a2s512rb/3_5_place_dp.odb` |
| CTS | pass | `a2s512rb/4_1_cts.odb` |
| global routing | **not converged** | best run: 5,671 overflow at 9.9% utilisation (`5_1_grt-failed.odb`) |
| detailed route / SPEF / SDF / STA | not reached | — |
| Icarus SDF | synthesis-netlist boot transcript only | `sim/icarus-sdf-boot-prefix.log` |

No routed signoff netlist, SPEF, SDF or STA report is claimed.  The remaining
blocker is local pin-escape congestion under the macro rows (met1/met2), not
routing capacity: even at density 0.08 with 300 um macro channels the router
leaves ~10k overflow at 12% utilisation.

## Layout

```
sim/       Icarus SDF boot transcript (synthesised netlist, earlier macro set)
```

The routed-style artifacts (`netlist/`, `sta/`, `flow.json`) are intentionally
absent because the route did not converge.

## Reproduce

1. Build the 13 ROM bank macros:
   `make DESIGN_CONFIG=/a2/top/config_bankNN.mk FLOW_VARIANT=qNN finish do-generate_abstract`
   for NN = 00..12.
2. Build the top: `make DESIGN_CONFIG=/a2/top/config_512rb.mk FLOW_VARIANT=a2s512rb NUM_CORES=8 finish`
   with `config_512rb.mk` = `../config/config_macro.mk`.
