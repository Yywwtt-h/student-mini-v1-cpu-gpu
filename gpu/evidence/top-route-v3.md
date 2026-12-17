# GPU 9000→10000 µm top-level route closeout (v3, 2026-12-17)

## Result summary

The rebuilt hard quadrants (unchanged 9000-era abstracts) are re-assembled on
a wider 10000 µm top die with aligned met5 power stripes. Top-level detailed
route now reaches **DRC 0**, finish **passes PSM** (VDD/VSS all shapes
connected, worst IR drop 0.27 mV / 0.02%), and a real top OpenRCX SPEF is
produced. Top-level antenna remains nonzero (762 nets / 765 pins), block
residuals remain (DRC 0/0/1/0, antenna 1/2/1/5), and real top-net timing is
still far from 10 ns. Final status remains **HOLD**.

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
  +870.4 µm = 32×27.2. This keeps the block met5 VDD/VSS stripes aligned with
  the top PDN grid (`STUDENT_MINI_TOP_MET5_OFFSET = 2.04`).
- All 2366 chip pins are inside the die (`x=0.5` / `x=9999.5`);
  the 262 non-block-edge extra pins are placed in the left-edge free gap
  6633.4–6988.36 µm at 1.36 µm pitch.

## Routing / physical results

Work:
`/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738`

Variant: `student-mini-gpu-final-794b653968028600`

- GRT: 102 s. DRT: 18 optimization iterations, final DRC **0**
  (iterations: 36,416 → … → 57 → **0**), wirelength 14,768,125 µm,
  129,901 vias.
- Finish `6_report`: PSM VDD/VSS **PASS**, `All shapes on net VDD/VSS are
  connected`, worst IR drop 0.27 mV (0.02%); `make_exit_code=0`.
- Top macro/pin audit: macros 4, supply pins 8/8 connected, signal pins
  reached 24,165, not_reached 0, floating outputs 943.
- **Top antenna residual: 762 nets / 765 pins** (`drt_antennas.log`,
  `5_2_route.json`). Post-route antenna repair was attempted on the earlier
  v2 route (default mode) and inserted 1059 diodes before failing in DRT with
  `DRT-1231 Pin vortex_physical_top_q2_inst/part__068558_ does not have access
  point`; v3 finish therefore ran directly on the DRC-0 database with
  `--antenna-rounds 0`, and the antenna residual is not claimed as zero.
- Top physical files produced:
  - `6_final.v` (5.7 MB), `6_final.spef` (109 MB, real OpenRCX),
    `6_final.sdc`, `6_final.def` (389 MB), `6_final.odb` (1022 MB).
  - `6_report.json`: finish setup WS −15.858 ns / TNS −2867.57,
    hold WS −1.641 ns / TNS −7.14 (ORFS finish STA with abstract block models).

## Full-chip STA with real top SPEF (v3)

Command: `fullchip_sta_v3` uses the top `6_final.v/.spef/.sdc` and all four
block `6_final.v/.spef` in OpenSTA (`gpu_fullchip_sta.tcl`), with real top and
block parasitics and propagated clocks.

| Metric | v3 (real top + block SPEF) | Previous v2 | Earlier fallback (ideal top) |
|---|---:|---:|---:|
| Setup WNS | **−19.328 ns** | −19.673 ns | −19.099 ns |
| Setup TNS | **−16,950.055 ns** | −17,281.646 ns | −12,644.094 ns |
| Hold WNS | **−1.648 ns** | −1.853 ns | +0.254 ns |
| Hold TNS | **−103.577 ns** | −158.271 ns | 0.0 ns |

Report: `fullchip-sta-v3/fullchip.rpt` (machine-readable summary in
`top-route-v3.json`). Real top-net RC makes the hold result negative; 100 MHz
is not closed even with the wider top layout.

## Remaining work / honest gaps

1. Top antenna residual 762 nets / 765 pins still needs repair (antenna diode
   insertion/rounds or a router strategy that avoids the block-pin access
   collision seen in v2 round 1).
2. Block residuals: UL DRC 1 (met2 macro short), antenna 1/2/1/5 = 9 residual
   nets; block setup WNS negative (−7.785/−9.216/−20.128/−8.753 ns).
3. Full-chip setup/hold not closed at 10 ns (−19.328 / −1.648 ns with real
   parasitics); the remaining gap is the GP-only netlist + SRAM half-cycle
   clock insertion/skew, needing timing/skew ECO or a resized netlist.
4. Top-level `finish` timing report in `6_report.json` and full-chip STA differ
   because `6_report` uses abstract block timing models; full-chip is the
   sign-off view.

Evidence files:
- `fullchip-sta-v3/fullchip.rpt`, `6_report.json`, `5_2_route.json`, `audit.log`,
  `completion.json`
- `top-route-v3.json` (paths, hashes, complete metrics)
- `top-route-fixes/` (top hook, config, pin/PDN layout scripts, OpenROAD guard
  patches)

**Overall status: HOLD (route DRC 0 + PDN PASS achieved; antenna, block residuals
and 100 MHz timing remain open).**
