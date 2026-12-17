# GPU 9000→10000 µm top-level route closeout (v3, 2026-12-17)

## Result summary

The rebuilt hard quadrants (unchanged 9000-era abstracts) are re-assembled on
a wider 10000 µm top die with aligned met5 power stripes. Top-level detailed
route reaches **DRC 0**, seven post-route antenna repair rounds clear the top
antenna violations to **0 nets / 0 pins**, finish **passes PSM** (VDD/VSS all
shapes connected, worst IR drop 0.27 mV / 0.02%), and a real top OpenRCX SPEF
is produced. The top route platform stage is **PLATFORM_PHYSICAL_ROUTE_STAGE_PASS**.

Full-chip 10 ns timing is still not closed with real top+block parasitics:
setup WNS **−19.302 ns**, hold WNS **−1.511 ns**. Block residuals remain
(DRC 0/0/1/0, antenna 1/2/1/5 = 9 nets). Final GPU re-signoff status remains
**HOLD** (antenna/DRC route gates pass for top, but timing and block residuals
remain).

## Top layout (v3)

- Die: **10000 × 10000 µm** (was 9000).
- Block origins (2×2 grid; block size 4426.12 µm each):
  - LL: (151.64, 151.64)
  - LR: (5421.64, 151.64)
  - UL: (151.64, 5421.64)
  - UR: (5421.64, 5421.64)
- Central cross channels: **843.88 µm** (was ~100 µm); die-edge margin 151.64 µm
  low side / 152.24 µm high side.
- Origin shifts relative to the original 9000 layout are exact multiples of the
  top met5 PDN pitch (27.2 µm): low-side +136.0 µm = 5×27.2; high-side
  +870.4 µm = 32×27.2. This keeps block met5 VDD/VSS stripes aligned with the
  top PDN grid (`STUDENT_MINI_TOP_MET5_OFFSET = 2.04`).
- All 2366 chip pins are inside the die (`x=0.5` / `x=9999.5`); the 262
  non-block-edge extra pins are placed in the left-edge free gap
  6633.4–6988.36 µm at 1.36 µm pitch.

## Routing / antenna / physical results

Final audited work:
`/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/b03cd8c42ce1259e020d5f5329aab6a4fbb768583f27aa2fd23a230bb1784916`

Initial route work:
`.../platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738`

Variant: `student-mini-gpu-final-794b653968028600`

- GRT: 102 s. DRT: 18 optimization iterations, final DRC **0**
  (iterations: 36,416 → … → 57 → **0**), wirelength 14,768,125 µm,
  129,901 vias.
- Post-route antenna repair rounds (each round kept DRC 0):
  1. default: 762 → 49 (1143 diodes)
  2. default: 49 → 8 (125 diodes)
  3. default: 8 → 3 (25 diodes)
  4. default: 3 → 1 (3 diodes)
  5. split: 1 → 1 (replaced net7174 hold8281/A with net6872 hold7925/A; 2 buffers)
  6. default: 1 → 1 (fixed net6872, detailed route produced net6889/hold7959/A; 1 diode)
  7. default: 1 → **0** (1 diode)
  Final finish includes 1298 antenna cells. Final audit:
  `PLATFORM_AUDIT_ANTENNA nets=0`, `Found 0 net violations / 0 pin violations`.
- `finish` `6_report`: PSM VDD/VSS **PASS**, `All shapes on net VDD/VSS are
  connected`, worst IR drop 0.27 mV (0.02%); `make_exit_code=0`.
- Top macro/pin audit: macros 4, supply pins 8/8 connected, signal pins
  reached 24,165, not_reached 0, floating outputs 943.
- Top physical files produced:
  - `6_final.v` (5.7 MB), `6_final.spef` (109 MB, real OpenRCX),
    `6_final.sdc`, `6_final.def` (389 MB), `6_final.odb` (1022 MB).
  - `6_report.json` finish STA: setup WS −15.865 ns / TNS −2868.72,
    hold WS −1.705 ns / TNS −15.626 (ORFS finish STA with abstract block models).

## Full-chip STA with real top SPEF (v3 final)

Command: `fullchip_sta_v3` uses the top `6_final.v/.spef/.sdc` and all four
block `6_final.v/.spef` in OpenSTA (`gpu_fullchip_sta.tcl`), with real top and
block parasitics and propagated clocks.

| Metric | v3 final (antenna-clean top) | v3 pre-antenna | Earlier ideal-top fallback |
|---|---:|---:|---:|
| Setup WNS | **−19.302 ns** | −19.328 ns | −19.099 ns |
| Setup TNS | **−16,805.186 ns** | −16,950.055 ns | −12,644.094 ns |
| Hold WNS | **−1.511 ns** | −1.648 ns | +0.254 ns |
| Hold TNS | **−82.407 ns** | −103.577 ns | 0.0 ns |

Report: `fullchip-sta-v3/fullchip.rpt`; machine-readable summary in
`top-route-v3.json`. Real top-net RC makes hold negative; 100 MHz is not
closed even with the wider top layout. Timing/skew ECO or a resized netlist is
still needed.

## Top platform sign-off (official audit record)

Final reaudit work:
`/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/b03cd8c42ce1259e020d5f5329aab6a4fbb768583f27aa2fd23a230bb1784916`

- Status: **PLATFORM_PHYSICAL_ROUTE_STAGE_PASS**
- `route_metrics`: DRC 0, antenna_nets 0, antenna_pins 0,
  budget_setup_ws −15.8654 ns, budget_hold_ws −1.70454 ns
  (`timing_signoff: full-chip STA`; negative timing is not a pass, hence overall
  chip re-signoff remains HOLD).
- `macro_audit`: macros 4, supply 8/8 connected, signal pins 25,108,
  reached 24,165, unrouted 0, floating outputs 943, power_grid VDD/VSS PASS.

## Remaining work / honest gaps

1. Block residuals: UL DRC 1 (met2 macro short), antenna 1/2/1/5 = 9 residual
   nets; block setup WNS negative (−7.785/−9.216/−20.128/−8.753 ns).
2. Full-chip timing not closed at 10 ns (−19.302 ns setup / −1.511 ns hold with
   real parasitics); the gap is the GP-only netlist + SRAM half-cycle clock
   insertion/skew, needing timing/skew ECO or a resized netlist.
3. Top-level `finish` timing report in `6_report.json` and full-chip STA differ
   because `6_report` uses abstract block timing models; full-chip is the
   sign-off view.

Evidence files:
- `fullchip-sta-v3/fullchip.rpt`, `6_report.json`, `5_2_route.json`,
  `5_2_route.initial.json`, `audit.log`, `audit-pins.log`, `completion.json`
- `top-route-v3.json` (paths, hashes, complete metrics, antenna rounds)
- `top-route-fixes/` (top hook, config, pin/PDN layout scripts, OpenROAD guard
  patches, antenna round scripts/log summary)

**Overall status: HOLD (top DRC 0 + antenna 0 + PDN PASS achieved; block
residuals and 100 MHz timing remain open).**
