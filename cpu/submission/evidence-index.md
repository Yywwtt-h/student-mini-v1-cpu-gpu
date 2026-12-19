# CPU-side checklist evidence index (stage 0)

Evidence rule: every non-zero checkpoint must point to a file + location +
number/text. This index is a working map; update it as new CPU runs finish.
GPU-specific rows are owned by the GPU side and are intentionally not filled
here.

| Checkpoint | CPU-side requirement | Current candidate evidence | Status |
|---|---|---|---|
| A1.1 | Datatypes per SPEC | `release/SPEC.json`; CPU assets golden/records; optimization firmware and design notes | Audit pending against SPEC fields |
| A1.2 | Ranges, saturation, K<=4, split in {1,2,4} | CPU cases with scenario labels such as `int8-max`, `int8-min`, `saturate-max`, `saturate-min`, `scale-*`, `four-splits`; `cpu/submission/results/evidence_audit.json` | Existing baseline records pass; organize boundary evidence table |
| A1.3 | BF16 round-to-nearest-even and saturation | CPU cases `rne-positive-even`, `rne-positive-odd`, `rne-negative-even`, `rne-negative-odd`; `cpu/assets/data/golden/vectors.jsonl` | Existing baseline records pass; quote code/golden locations |
| A1.4 | Version binding (hardware, model, dataset, toolchain) | `release/SPEC.json`, `cpu/assets/data/nano/model-card.json`, `cpu/assets/data/golden/manifest.json`, toolchain/version records | Collect SHA-256/version table |
| A2.1 | CPU basic 01-12, bitwise golden, four locations | Baseline RTL: `cpu/assets/data/records/cpu.jsonl`; optimized RTL: `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json` (both 1000/1000 golden); golden `vectors.jsonl` | Two RTL locations present; baseline/optimized routed-netlist 1000-case matrices missing |
| A2.2 | CPU boundary 13-24 | Same files; both RTL arms match golden boundary cases bitwise | Two RTL locations present; routed-netlist matrices missing |
| A2.3 | CPU layout/illegal input 25-30 | Same files; both RTL arms match golden illegal-input status/bits | Two RTL locations present; routed-netlist matrices missing |
| A2.4 | CPU protocol/recovery 31+ | Same files; both RTL arms match golden protocol status/bits | Two RTL locations present; routed-netlist matrices missing |
| A3.1 | CPU 12 frozen questions token match | `cpu/assets/data/nano/sessions.json`; `cpu/optimizations/p3-cpu-fast-numeric/results/host-preflight-12of12.json` | 12/12 PASS on RTL; add log path index |
| A3.2 | CPU open question reasonable/honest | `cpu/optimizations/p3-cpu-fast-numeric/interactive/results/open-probes-cpu.{txt,json}` + `chat-sqrt5.txt`: `根号5等于几？` honest fallback; `你好吗？`/`你是谁`/`一加一？` reasonable; `3+4是多少？` honest failure | Measured on CPU RTL; report A3.2 records both reasonable and honest-failure results |
| A3.3 | CPU no fabrication | Same open-question transcripts (`我无法获知实时天气。` not fabricated facts) | Quoted in report A3.2/A3.3 |
| A3.4 | Explain why it answers that way | Report A3.4 using vocabulary/training/parameter count | Written |
| A3.5 | CPU RTL and routed-netlist token match | RTL 12/12 + interactive; routed-netlist zero-delay Verilator 11-token chat; Icarus SDF 11-token still running | RTL/gate functional present; Icarus SDF pending |
| A4.1 | Environment and one-command reproduction | `reproduce_all_evidence.sh`, `cpu/submission/repro/`, `gpu/analysis/reproduce_gpu_all.sh`, CPU 1000 replay tool; clean-machine boundary documented | Prepared-host validation done; clean-machine tool install boundary explicit |
| A4.2 | Seeds and input SHA-256 | `cpu.jsonl`; ablation `interactive_ablations.json` + `run_provenance.json`; D.1 `cpu-1000-rtl/*/input-manifest.json`, `provenance.json`, `raw/SHA256SUMS` | Present for all new runs |
| A4.3 | Raw logs/data for every conclusion | `cpu/assets/`, `p3-cpu-fast-numeric/results/` (incl. `cpu-1000-rtl/raw/*_console.log`, ablation logs), `physical-cpu/a2/results/final-2026-12-16/` | Raw logs indexed; unlogged 4-column historical row removed |
| B1.1 | Logic-effort hand calc vs STA stage by stage | CPU A2 setup path reports in host evidence; hand calc pending | To write |
| B1.2 | Elmore hand calc vs extracted wire delay | CPU A2 SPEF/DEF path RC; hand calc pending | To write |
| B1.3 | alpha C V^2 f with activity source vs power report | CPU power assets (`cpu/assets/power/`, `assets/data/resources/cpu-gate-power-*`) | Gather activity source and compare |
| B1.4 | Explain deviation with data | Same as above | To write |
| B2.1 | Predict before change with formula/value | Existing P3 fast-numeric design and historical logs; add explicit pre-change prediction where new experiments needed | Partially available |
| B2.2 | Measure vs predict and explain gap | P3 fast-numeric vs baseline; A2 experiments | To write |
| B2.3 | Compare >=2 options with speed/area/power | P3 fast-numeric vs alternatives; A2 pin-buffer vs bypass experiments in `a2/results/host-2026-12-15/` | Data collection needed for area/power of rejected option |
| B3.1 | Setup/hold equations with real numbers matching report | Final CPU A2 STA after closure | Blocked on A2 closure |
| B3.2 | Conditions table (V/T/corner/clock/activity) | `release/SPEC.json`, SDC, lib corner, power data | Gather into table |
| B3.3 | Correctness criterion and bitwise comparison | golden `vectors.jsonl`, records comparison fields, `evidence_audit.json` | Present for baseline; document method |
| B4.1 | One figure one point | Report figures | To write |
| B4.2 | Separate hardware cycles vs simulation wall time | CPU metrics and logs include both; units table needed | To write |
| B4.3 | Sources, changes, unfinished | This index + A2 STATUS + git history | Maintain |
| C.1 | Three operators, fixed-point formats, CPU/GPU difference | CPU optimization design notes and assets; GPU comparison to be supplied by GPU side | CPU part available |
| C.2 | Bottleneck with cycles and critical path; predict and verify | P3 metrics, A2 timing reports | Organize |
| C.3 | One-variable controlled experiments/ablations | Need CPU P3 ablation runs plus existing A2 comparisons | To run/write |
| C.4 | Model failure points and transferable prediction | A2 placement-vs-SPEF history in `a2/STATUS.md`; P3 4-column failure notes in optimization docs | Strong raw material; write |
| D.1 | CPU geometric-mean speedup over 1000 cases / 3 ops | `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json`: both arms 1000/1000 golden; geomean 1.34205x (P1 1.18770x, P2 1.42127x, P3 1.42945x) | Complete for RTL before/after; raw logs in `raw/` |
| D.2 | CPU valid promotion on RTL + routed netlist, signoff | Need final routed netlist timing >=0, DRC/antenna=0, and both correctness runs | Pending physical closure + matrix |
| D.3 | Per-change ablations explain speedup | P3 fast-numeric code/firmware; need ablation runs | Need design + runs |
| D.4 | CPU NanoChat first-token/per-token/whole-session times | Existing interactive one-question cycles; need all three times and >=2% main metric | Need formal measurement |
| D.5 | CPU cost report: area, power/energy, memory traffic, slowdowns | Report D.5 + `cpu-1000-rtl.json`: full 1000-case slowdown list (999 faster / 1 slower `P1-MINI-29` seed 2 +7.38% cycles); instruction/ibus/dbus changes; power/area caveats stated | Measured and honest |
| GPU rows | A2 GPU, A3 GPU, D GPU | Owned by GPU side | Not built here |

## Current status (2026-12-17)

1. CPU A2 routed timing/DRC/antenna closure after the SRAM-wrapper functional
   ECO is complete on host: setup WNS +0.0290318888 ns, hold WNS
   +0.1187212584 ns (TNS 0, 0 violating endpoints), DRC 0, antenna 0;
   see `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/`
   (raw host snapshot `/home/ywt/cpu-resignoff/a2/backup_wrapperfix/`).  Final
   SPEF/SDF/netlist/DEF/SDC are generated and preserved there (compressed) and
   full setup/hold path reports (`eco_wrapper_sta_*_full.rpt`) are saved.
2. Icarus SDF annotation is clean (42,423 timing instances annotated, 0
   unannotated, 0 zero-arc); short SDF run reaches first console byte at cycle
   4532.  A fresh full 11-token Icarus SDF run with the corrected `tb_sdf.sv`
   marker widths, negedge question drive (fixing a posedge/clock-tree-insertion
   race found when the prior run echoed corrupted question bytes), and SDRAM
   init mapping was rebuilt and restarted from reset on 2026-12-18 in
   `/home/ywt/cpu-resignoff/a2/sim_final_fixed/` and was still running at
   snapshot time.  The auxiliary zero-delay Verilator gate-level run of the
   same final netlist completes the full chat with the frozen 11 tokens
   (`results/final-2026-12-16/sim/verilator-gate-chat-console.txt`, status=0,
   tb CHAT_DONE cycle 10,686,632; firmware cycles 9,663,181).
3. B1 hand calculations are reproducible in
   `cpu/submission/scripts/b1_hand_calc.py` -> `results/b1_hand_calculations.json`;
   interactions ablations and pre-measurement predictions are in
   `cpu/optimizations/p3-cpu-fast-numeric/results/`; report B/C/D sections and
   four one-point SVG figures (`report/figures/`) are written.
4. Still open/not claimed: complete Icarus SDF 11-token run; routed-netlist
   1000-case CPU matrices (baseline RTL `cpu.jsonl` and optimized RTL
   `results/cpu-1000-rtl/` are present); final A2 activity power replay; GDS
   merge (host lacks KLayout and ROM-bank `6_final.gds`); clean-machine
   end-to-end tool installation (combined entry validated on prepared WSL host).
