# GPU hand-calculation evidence (B1.1 / B1.2 / B1.3)

All files here are GPU-only. No CPU files were modified.

## Inputs

| Input | Path / SHA-256 |
|---|---|
| v3 routed STA report | `gpu/evidence/fullchip-sta-v3/fullchip.rpt` (setup worst path `-19.302 ns`) |
| Detailed STA fields report (same v3 netlist + SPEF, with per-stage `Fanout/Cap/Slew/Delay/Time`) | `gpu/evidence/handcalc/sta-fields/sta-fields.rpt` SHA-256 `6f2664a8b648d68cc6dca09f9c189a9bc1bc043501deaa0ce27b354960ff6d2f` |
| q2 routed block netlist | `gpu/evidence/ul-9000-final/6_final.v` SHA-256 `b848d3b96b284c7cb86eb79dc7534c051f8f636b443f35ebc57df2b71d28e2a1` |
| q2 routed block SPEF | `gpu/evidence/ul-9000-final/6_final.spef` SHA-256 `46ec668c70a1cc9cfceaae2c141903e862034168d2bb99520a0a5f8729911b4d` |
| sky130 TT liberty | `/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib` SHA-256 `ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9` |
| power SAIF | `gpu/assets/power/p1-seed01/window.saif.gz` |
| frozen routed power SPEFs | `gpu/assets/physical/top/6_final.spef.gz` and four `gpu/assets/physical/vortex_physical_top_q*/6_final.spef.gz` |

## Generated files

| File | Purpose |
|---|---|
| `conditions.json` | Test-condition table values and source paths (B3.2) |
| `format-variants.json` | C1 host format/config study: standard host vs `sat8` range clamp and `round_trunc` rounding variant over frozen P3 vectors |
| `logical-effort-vs-sta.json/.csv` | 43 data-path stages: per-stage characterized logical-effort estimate vs STA cell delay (B1.1), all Elmore variants merged per stage |
| `elmore-vs-spef.json/.csv` | RC-tree Elmore delay vs OpenSTA extracted wire delay for all stage nets; top 8 long nets in report (B1.2) |
| `power-abcvf.json/.csv` | Per-module alpha*C*V^2*f hand estimate (wire and wire+Liberty pin cap) vs OpenROAD power report (B1.3) |
| `sta-fields/sta-fields.rpt` | Reproducible detailed path report with fields (2.5 h wall-clock on the prepared WSL assets because the four block SPEFs total >180 MB compressed) |

## Commands (WSL, prepared GPU environment)

From the repository root:

```bash
# 1) Detailed v3 full-chip path report with fields (writes gpu/evidence/handcalc/sta-fields/)
bash gpu/analysis/run_sta_fields.sh

# 2) Hand calculations from the checked-in report/SPEF/Liberty
python3 gpu/analysis/scripts/handcalc.py
python3 gpu/analysis/scripts/power_abcvf.py
python3 gpu/analysis/scripts/format_variant_study.py
python3 gpu/analysis/scripts/generate_figures.py
python3 gpu/analysis/scripts/build_report.py
```

`handcalc.py` uses `liberty_effort.py` (NLDM linear-fit characterization at reference slew 10 ps) and `spef_elmore.py` (RC-tree Elmore). See `gpu/evidence/GPU-FINAL-REPORT.md` sections 4.1–4.4 for formulas, tables, and deviation explanations.

## Known limits / conventions

- Logical effort is normalized to `sky130_fd_sc_hd__inv_1` and characterized at 10 ps input slew; the real path has 20.5 ps–8.908 ns slews and NLDM extrapolation, which produces the reported per-stage deviations (mean |err| 33.1%, 38/43 within ±50%).
- Elmore baseline charges SPEF coupling caps to the local node; `coupling_half` and `coupling_drop` are kept as sensitivity columns. OpenSTA's coupling handling differs; see the two long-net comparisons.
- The power hand model covers SPEF `*D_NET` total cap (including coupling as stored by SPEF) + Liberty load pin cap; standard-cell internal power and the top boundary nets not matched to SAIF leaf pins are excluded and quantified in the report.
- The full-chip STA v3 is still HOLD for 10 ns timing; these hand calculations explain the v3 view and do not claim signoff closure.
