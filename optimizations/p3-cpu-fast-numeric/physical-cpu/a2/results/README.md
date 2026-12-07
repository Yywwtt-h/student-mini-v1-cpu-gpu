# A2 results

All artifacts here belong to the new `p3-fast-numeric` A2 implementation; the
baseline `main` tree is unchanged.

## Layout

```
netlist/   6_final.v.gz, 6_final.def, 6_final.sdf.gz, 6_final.spef.gz, 6_final.sdc
sta/       OpenSTA setup/hold/wns/tns reports and the ORFS stage metrics
sim/       Icarus console transcript, SDF coverage/token check, run log
flow.json  setup/hold WNS, instance count/area, DRC and antenna counts
rom.json   firmware image check (12865 words vs the validated RTL ROM)
```

## Acceptance

| Check | Result |
| --- | --- |
| routed top, 100 MHz | see `flow.json` |
| setup/hold WNS | see `flow.json` |
| detailed-route DRC / antenna | see `flow.json` |
| SRAM macro power connectivity | see `sta/2_4_floorplan_pdn.json` / PDN log |
| SDF cell coverage | `sim/sdf-check.json` |
| Icarus SDF transcript | `sim/console.out` / `sim/sim.log` |

The physical netlist, SDF and SPEF are the signoff artifacts.  The Icarus
timing model and adapted simulator SDF are generated only for simulation; see
`../scripts/` and the notes in `../README.md`.
