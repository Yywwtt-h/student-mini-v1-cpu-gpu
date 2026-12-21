# CPU-side checklist evidence index

Evidence rule: every non-zero checkpoint points to a file + location + raw
number/text. GPU-specific rows are owned by the GPU side and are intentionally
not filled here. `release/` is read-only and unchanged.

## A1/A2 — compliance, correctness, physical signoff

| Checkpoint | Requirement | Evidence (file -> raw number/text) | Status |
|---|---|---|---|
| A1.1 | Datatypes per SPEC | `release/SPEC.json` (SHA-256 in `results/a1_a2_evidence.json`); `cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_native_nano.c`, `.../software/student_mini_scalar.c`; `cpu/assets/data/golden/vectors.jsonl` | INT8 inputs, INT32 accumulation, Q5.11 score, Q1.15 exp, BF16-RNE output; fast paths keep the same types/formats |
| A1.2 | Ranges, saturation, splits, scale range | `cpu/submission/results/a1_a2_evidence.json` (`baseline_cpu_records.scenario_counts`, `range_like_scenarios`); `cpu/assets/data/golden/vectors.jsonl`; gate matrix `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json` (`all_1000.by_checklist_category_pass` 360/360 boundary cases, both arms) | Baseline RTL 1000/1000 PASS; both final A2 routed-netlist arms 1000/1000 golden (incl. boundary/scale/saturation) |
| A1.3 | BF16 RNE and saturation | `cpu/assets/data/golden/vectors.jsonl` (`rne-positive-even/odd`, `rne-negative-even/odd`, `saturate-max/min`); `student_mini_native_nano.c` `mini_bf16_rne`; `student_mini_scalar.c` `rne_32768`/32-bit RNE; `results/cpu-1000-rtl/cpu-1000-rtl.json`, `results/cpu-1000-gate/cpu-1000-gate.json` | Baseline + optimized RTL and both routed-netlist arms match golden bits 1000/1000; host preflight 12/12 bitwise |
| A1.4 | Version binding | `results/a1_a2_evidence.json` (`spec.sha256`, `assets_sha256`: golden `b96fc48d...`, records `36496672...`, model `d251f735...`, sessions `0f6fc73b...`); report §1 toolchain: Verilator 5.032, Icarus 14.0, OpenROAD `90e29809...`, Yosys 0.69, Python 3.14.4, gcc 15.2.0 | Hardware/model/dataset/toolchain versions + hashes recorded; full PDK file hashes not recorded (stated) |
| A2.1 | CPU basic cases 01–12, four matrices | Baseline RTL: `cpu/assets/data/records/cpu.jsonl` (1000 rows, 360/360 basic category PASS); optimized RTL: `results/cpu-1000-rtl/cpu-1000-rtl.json`; routed netlist baseline+optimized: `results/cpu-1000-gate/cpu-1000-gate.json` (`cases=1000`, `output_match_*_vs_golden=true`, category pass 360/360) | Four locations present, bitwise golden 1000/1000 each |
| A2.2 | CPU boundary cases 13–24 | Same four sources; `a1_a2_evidence.json` boundary scenarios (`rne-*`, `saturate-*`, `scale-*`); gate matrix category pass 360/360 | Present in all four matrices |
| A2.3 | CPU layout/illegal input 25–30 | Same four sources; gate matrix category pass 180/180 with golden status/bits | Present in all four matrices |
| A2.4 | CPU protocol/recovery 31+ | Same four sources; gate matrix category pass 100/100 with golden status/bits; `cpu/assets/data/records/cpu.jsonl` 90 `cpu-protocol-run` + 10 RTL rows | Present in all four matrices |
| A2 physical | Final routed closure | `physical-cpu/a2/results/final-2026-12-16/README.md`, `eco_wrapper_sta.log` (setup WNS **+0.0290318888 ns**, hold WNS **+0.1187212584 ns**, TNS 0/0, 0 violating endpoints), `eco_wrapper_route.log` + empty `eco_wrapper_drc.rpt` (DRC 0), `final_check_antenna.log` (`CHECK_ANTENNAS_RC=0`), final uncompressed netlist `6_final.v` SHA-256 `70ccf785...9e0e0` (checked-in `6_final.v.gz` SHA-256 `1020239d...f17fc19`) in `results/cpu-1000-gate/provenance.json` | Routed netlist `6_final.v` same for both gate arms; signoff passed |
| Gate matrix | Routed-netlist 1000-case before/after | `results/cpu-1000-gate/cpu-1000-gate.json`; raw `results/cpu-1000-gate/raw/{baseline,optimized}_console.log` + `raw/SHA256SUMS`; `provenance.json`; scripts `tools/prepare_cpu_1000_gate.py`, `tools/run_cpu_1000_gate.sh`, `tools/scalar_1000_gate_tb.sv`, `scripts/analyze_cpu_1000_gate.py` | Zero-delay Verilator functional gate sim of final A2 `6_final.v` with final SRAM/SDRAM models + 13 ROM banks from each arm's scalar-1000 firmware; both arms 1000/1000 golden; gate cycles/instructions/ibus/dbus identical to RTL case-by-case; per-case cycle geomean **1.34205x** same as RTL |
| Icarus SDF | Timing-annotated gate simulation | `physical-cpu/a2/results/final-2026-12-16/sim/README.md`; `sdf_annotation_check.json` (42,423/42,423 annotated, 0 unannotated, 0 zero-arc); `icarus-sdf-boot-prefix-fixed.log` (first console byte cycle 4532); host `/home/ywt/cpu-resignoff/a2/sim_final_fixed/sim.vvp` | Full 11-token Icarus SDF run still running (restarted, only first console byte at snapshot); **not claimed complete** |

## A3/A4 — small model, reproducibility, provenance

| Checkpoint | Requirement | Evidence | Status |
|---|---|---|---|
| A3.1 | CPU 12 frozen questions token match | `cpu/assets/data/nano/sessions.json` (12/12 PASS token match); `results/host-preflight-12of12.json` (optimized 12/12 token/hidden/logits bitwise) | RTL 12/12 PASS both baseline and optimized |
| A3.2 | Open questions reasonable/honest | `interactive/results/open-probes-cpu.{txt,json}`, `interactive/results/chat-sqrt5.txt`: `根号5等于几？` honest weather fallback; `你好吗？`→`你好！`; `你是谁`→`我是小助手。`; `一加一？`→`等于二。`; `3+4是多少？` honest failure recorded | Measured on CPU RTL; both reasonable and honest-failure cases reported |
| A3.3 | No fabricated facts | Same open-question transcripts (`我无法获知实时天气。` for unknown realtime question) | Quoted in report A3.2/A3.3 |
| A3.4 | Explain why it answers that way | `report/REPORT.md` A3 section: 11,344-parameter frozen NanoChat, vocab 256, 1 layer/1 head/hidden=16/intermediate=16, training domain greeting/self-intro/weather honest fallback/fixed arithmetic | Written |
| A3.5 | Real execution, RTL and routed-netlist tokens | RTL: `interactive/results/chat-sqrt5.txt` + 12/12 regression `chat-regression-12of12.txt`; final A2 zero-delay Verilator gate chat: `physical-cpu/a2/results/final-2026-12-16/sim/verilator-gate-chat-console.txt` (`STUDENT_CHAT_DONE` cycle 10,686,632, status=0, count=11, tokens `[67,69,84,97,90,56,71,51,82,8,4]`); gate matrix `results/cpu-1000-gate/` 1000/1000 tokens/status | RTL + routed-netlist functional gate passes; Icarus SDF full 11-token still pending (not claimed) |
| A4.1 | Environment + one-command reproduction | `setup_and_reproduce.sh`, `reproduce_all_evidence.sh`, `cpu/submission/repro/run_cpu_audit.sh`, `tools/run_cpu_1000_rtl.sh`, `tools/run_cpu_1000_gate.sh`; `report/REPORT.md` §A4 | Validated on prepared WSL host (`SKIP_GPU=1 bash setup_and_reproduce.sh` rc=0); GPU assets/VexRiscv/LUT/KLayout clean-machine one-click installation not validated (boundary explicit) |
| A4.2 | Seeds + input SHA-256 | `cpu.jsonl` per-row seed/prng/input_sha256; `results/cpu-1000-rtl/{baseline,optimized}/input-manifest.json` + `inputs.json` + `provenance.json` + `raw/SHA256SUMS`; `results/cpu-1000-gate/provenance.json` + `raw/SHA256SUMS` (BIOS/ROM/SDRAM/netlist/log hashes); ablation `interactive_ablations.json` + `run_provenance.json` | Present for all new runs |
| A4.3 | Raw logs for every conclusion | `cpu/assets/`; `results/ablations-2026-12-17/*.log`; `interactive/results/*`; `results/cpu-1000-rtl/raw/*_console.log`; `results/cpu-1000-gate/raw/*_console.log` + compile/run logs; `physical-cpu/a2/results/final-2026-12-16/*.log/*.rpt`; figures under `report/figures/` | Raw logs + hashes indexed; unlogged historical 4-column row removed from report |
| B4.3 | Sources, changes, unfinished | `report/REPORT.md` §B4.3; `results/cpu-1000-gate/provenance.json`; `physical-cpu/a2/STATUS.md`; git history | `release/` read-only; CPU RTL unchanged; firmware/patch/ECO/testbench scripts documented; unfinished items listed |

## B — model vs simulation/calculation

| Checkpoint | Evidence | Status |
|---|---|---|
| B1.1 | `cpu/submission/results/b1_hand_calculations.json`, `cpu/submission/scripts/b1_hand_calc.py`; report B1.1 table; final path `eco_wrapper_sta_setup_paths.rpt` | Logic-effort hand calc +7.46% vs STA (macro+4 stages 1.8855 vs 1.7547 ns); grounded-load variant -6.32% |
| B1.2 | `b1_hand_calculations.json` (`elmore_net_09842`); `6_final.spef.gz`; `eco_wrapper_sta_setup_paths.rpt` line 16 (wire 0.2972 ns) | Elmore full coupling +6.2% (315.538 vs 297.2 ps), half -32.7%, grounded -71.6%; coupling = 72.49% of net cap |
| B1.3 | `b1_hand_calculations.json`; `cpu/assets/power/p3-seed01/window.saif.gz` + `power.json`; `results/cpu_power_summary.json` | αCV²f wire+pin 48.257 mW vs report switching 48.253 mW (+0.009%); total report 170.471 mW incl. internal 121.797 mW; final A2 new-netlist activity power replay not yet measured |
| B1.4 | Report B1.4 table + B1.1/B1.2/B1.3 data | Explains each deviation (coupling cap 72.49%, pin cap omission -40.2%, internal power 71.4%, I-cache effects) |
| B2.1 | `results/ablation-predictions-2026-12-17.md` (written before runs); report B2.1 prediction formulas | Predictions recorded: baseline ~11.825M, no_q5 ~10.210M, no_q22 ~9.940M, no_inline ~9.685M, optimized ~9.663M cycles |
| B2.2 | `results/ablations-2026-12-17/interactive_ablations.json` + `*_chat.log`; report B2.2 table | Measured 12,061,254 / 12,245,980 / 10,932,018 / 9,961,161 / 9,663,201 cycles; deviations +2.0%/+19.9%/+10.0%/+2.9%/~0%; all 11 tokens exact |
| B2.3 | Report B2.3 table; ablation data; `results/cpu_power_summary.json` | Four firmware options compared on cycles, I-bus bytes, area (same 8,191,850 um²), power/energy estimates (estimates labeled non-measured); adopted fast-numeric |
| B3.1 | `physical-cpu/a2/results/final-2026-12-16/eco_wrapper_sta_setup_paths.rpt`, `eco_wrapper_sta_hold_paths_full.rpt`; `eco_wrapper_sta.log` | Setup equation arrival 9.4710 ns / required 9.5000 ns / WNS +0.0290318888 ns; hold arrival 2.4792 / required 2.3605 / WNS +0.1187212584 ns |
| B3.2 | Report B3.2 conditions table; `6_final.sdc`; `6_final.spef.gz`; `p3-seed01/window.saif.gz` | Corner tt 1.8V 25°C 100MHz; SPEF/SAIF activity/verification scopes tabulated; final A2 power replay pending stated |
| B3.3 | `cpu/assets/data/golden/vectors.jsonl`; `results/a1_a2_evidence.json`; `host-preflight-12of12.json`; `chat-regression-12of12.txt`; `results/cpu-1000-gate/cpu-1000-gate.json` | Bitwise criterion + baseline/optimized RTL and routed-netlist gate 1000/1000; NanoChat tokens exact; SDF annotation/short run + Icarus long run pending |
| B4.1 | `report/figures/fig1_critical_path_stages.svg` .. `fig4_nanochat_timing.svg`; report B4.1 | Four one-point figures present and described |
| B4.2 | Report B4.2; `STUDENT_CHAT_STATUS` logs; Verilator wall times; `results/cpu-1000-gate/raw/*_run.log` | Hardware cycles vs simulator wall time separated; `cycles × 10 ns` only 100 MHz conversion |

## C — understanding

| Checkpoint | Evidence | Status |
|---|---|---|
| C.1 | Report C.1; `release/SPEC.json`; `student_mini_native_nano.c`; `student_mini_scalar.c`; `task.md` | Three operators, fixed-point formats, CPU RV32IM scalar vs GPU Vortex SIMT differences, transfer prediction |
| C.2 | Report C.2; `results/baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt`; A2 STA path reports; `results/ablations-2026-12-17/` | P3 58.8% of operator cycles, -45.71% after opt; hardware bottleneck separate (setup WNS +0.0290 ns, hold +0.1187 ns); predictions checked |
| C.3 | Report C.3; `results/ablations-2026-12-17/README.md` + JSON/logs; `results/ablation-predictions-2026-12-17.md`; `results/cpu-1000-rtl/`, `results/cpu-1000-gate/` | Fixed input/image/question; five variants; alternative explanations (I-cache I-bus) excluded with counters; 1000-case arms double-checked |
| C.4 | Report C.4; `a2/STATUS.md` lines 322–328; B1/B2 data; `sim/icarus-*` bug evidence | Transferable reflections: I-cache vs local speed, placement vs SPEF 2.36 ns gap, coupling/load modeling, verification-boundary lessons |

## D — measured results and honesty

| Checkpoint | Evidence | Status |
|---|---|---|
| D.1 | `results/cpu-1000-rtl/cpu-1000-rtl.json`; `results/cpu-1000-gate/cpu-1000-gate.json`; raw `*_console.log` + `provenance.json` + `raw/SHA256SUMS` | RTL and routed netlist both: baseline/optimized 1000/1000 golden; per-case cycle geomean **1.34205x (+34.20%)** (P1 1.18770x, P2 1.42127x, P3 1.42945x), sums 41,400,352→27,900,930; 999 faster / 1 slower; frozen-record cross-check 1.54855x (scaffold note documented) |
| D.2 | Final A2 signoff (`final-2026-12-16/eco_wrapper_sta.log`: setup +0.0290318888 ns, hold +0.1187212584 ns, TNS 0, DRC 0, antenna 0); 1000-case RTL + routed-netlist matrices (`cpu-1000-rtl/`, `cpu-1000-gate/`); gate chat 11-token (`verilator-gate-chat-console.txt`) | Signoff passed; RTL + final A2 routed-netlist both arms 1000/1000 golden, same 1.34205x speedup (≥0.1%), gate counters identical to RTL; functional gate evidence is zero-delay Verilator; Icarus SDF full 11-token still pending (stated, not hidden) |
| D.3 | Report D.3; `results/ablations-2026-12-17/interactive_ablations.json` + logs; `results/ablation-predictions-2026-12-17.md` | Per-change ablations: no_q5 +26.7%, no_q22 +13.1%, no_inline +3.1%, baseline +24.8% vs optimized; instruction/I-bus/D-bus counters; not simple additive due I-cache |
| D.4 | Report D.4 table; `results/nanochat-timing-table.json`; `results/baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt`; `interactive/results/chat-sqrt5.txt` | One-shot first token 3,368,158→2,693,065 (-20.04%), per-token avg 849,238.7→700,508.8 (-17.51%), whole session 11,860,794→9,698,379 (-18.23%); interactive whole session 12,061,254→9,663,201 (-19.88%); gate chat firmware timer 9,663,181 (Δ20 vs RTL) |
| D.5 | Report D.5; `results/cpu-1000-rtl/cpu-1000-rtl.json`; `results/cpu-1000-gate/cpu-1000-gate.json`; `results/cpu_power_summary.json` | Costs listed: instructions -34.96%, I-bus -24.89%, D-bus -51.75% (1000-case); 1 slower case ordinal 281 `P1-MINI-29` seed 2 cycles +7.38% (-6.88% speedup, 1,300→1,396, 591 instr, D-bus 312→540); area 8,191,850 um²/29% unchanged; power baseline 170.471 mW, p3 mean 184.026 mW, final A2 activity power replay **not measured** (stated); NanoChat P1 +3.77% noted |

## Current status (2026-12-20)

1. **CPU 1000-case four-location matrix is complete**:
   - baseline RTL `cpu.jsonl` (1000/1000 PASS);
   - optimized RTL `results/cpu-1000-rtl/cpu-1000-rtl.json` (both arms 1000/1000 golden);
   - baseline routed netlist and optimized routed netlist on the **same final A2
     `6_final.v`** in `results/cpu-1000-gate/cpu-1000-gate.json` (both arms
     1000/1000 golden; per-case cycles/instructions/ibus/dbus equal to RTL;
     geomean 1.34205x; raw transcripts + hashes in `results/cpu-1000-gate/raw/`
     and `provenance.json`).
2. **Final A2 physical signoff**: setup WNS +0.0290318888 ns, hold WNS
   +0.1187212584 ns, TNS 0, DRC 0, antenna 0; files in
   `physical-cpu/a2/results/final-2026-12-16/`.
3. **Gate functional chat**: same final netlist + corrected SDRAM init completes
   11 tokens (`verilator-gate-chat-console.txt`, status=0, count=11, firmware
   cycles 9,663,181). **Icarus SDF**: 42,423/42,423 annotated, 0 unannotated,
   0 zero-arc; short run first console byte cycle 4532; full 11-token Icarus SDF
   run reached READY at cycle 858,624 with exact question bytes and
   `prompt_tokens=8`, reached `A2_CYCLE 5200000`, then was paused at user
   request on 2026-12-21 (snapshot
   `results/final-2026-12-16/sim/icarus-sdf-pause-2026-12-21-*`; host task
   stopped/disabled) and is **not claimed complete** (no token/DONE reached yet).
4. **Open / not claimed**: full Icarus SDF 11-token timing run; final A2
   new-netlist activity power replay (only baseline physical top power report
   exists); GDS merge (host lacks KLayout/ROM-bank `6_final.gds`); clean-machine
   end-to-end one-command tool installation (combined entry validated on
   prepared WSL host with explicit boundaries).
5. Reproducible entries: `python3 cpu/submission/scripts/audit_cpu_evidence.py`
   → `results/evidence_audit.json`; `build_a1_a2_evidence.py` →
   `results/a1_a2_evidence.json`; `verify_submission.py` →
   `results/submission_verification.json` (`all_pass=true`, now including the
   1000-case gate matrix checks); 1000-case RTL/gate runs via
   `tools/run_cpu_1000_rtl.sh` and `tools/run_cpu_1000_gate.sh`.
