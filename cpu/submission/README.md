# CPU-only course submission workspace

This directory contains the CPU-side evidence package for the personal project
checklist (`清单-个人-设计与分析.md`). GPU work is maintained separately and is
not modified or duplicated here.

## Scope

- Owned here: CPU A1, CPU A2 rows, CPU A3 rows, A4, B/C for CPU material, and
  D CPU rows.
- Supplied by the GPU side: A2 GPU rows, A3 GPU rows, D GPU rows, and any
  report passage that explicitly compares CPU with GPU.
- Frozen baseline: `release/` is read-only and remains the source of baseline
  RTL, golden vectors, NanoChat weights, power data and baseline physical
  evidence.

## Layout

```text
cpu/submission/
  README.md                 this file
  evidence-index.md         checklist checkpoint -> evidence map (CPU scope)
  scripts/
    audit_cpu_evidence.py   read-only audit of currently available CPU assets
  results/
    evidence_audit.json     generated inventory (counts, hashes, paths)
  report/                   course report work in progress (CPU sections)
  repro/                    one-command CPU reproduction entry points
```

## Baseline audit (stage 0)

Run:

```bash
python3 cpu/submission/scripts/audit_cpu_evidence.py
```

The generated `results/evidence_audit.json` records the current evidence state:

- `cpu/assets/data/records/cpu.jsonl`: 1000 records covering 100 cases x 10
  seeds, 910 `vexriscv-rtl` and 90 `cpu-protocol-run`, all `PASS`, split
  360/360/180/100 across the checklist categories 01-12 / 13-24 / 25-30 / 31+.
- `cpu/assets/data/golden/vectors.jsonl`: 1000 golden vectors, 100 unique cases.
- `cpu/assets/data/nano/sessions.json`: 12/12 CPU sessions PASS and token match,
  all run with backend `vexriscv-rtl`; this is the frozen-baseline set.
- `cpu/optimizations/p3-cpu-fast-numeric/results/metrics.json`: existing
  one-question P3 fast-numeric metrics (P3 -45.71%, Q&A -18.23%).
- CPU A2 implementation status and host logs are under
  `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/`.

## Current progress (2026-12-20)

- CPU A2 routed closure plus the SRAM-wrapper functional ECO are complete:
  setup WNS +0.0290319 ns / hold WNS +0.1187213 ns (TNS 0, 0 violating
  endpoints), DRC 0, antenna 0, with final SPEF/SDF/netlist/DEF/SDC preserved
  in `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/`.
  Full setup/hold path reports (`eco_wrapper_sta_*_full.rpt`) are saved there.
- Icarus SDF annotation is clean: 42,423 timing cells annotated, 0
  unannotated, 0 zero-arc; the fixed short SDF run reaches first console byte
  at cycle 4532.  A fresh full 11-token Icarus SDF run with fixed
  `rtl/tb_sdf.sv` marker widths + negedge question drive (after exposing a
  posedge/clock-tree-insertion race in the prior prompt run) and corrected
  SDRAM init files was rebuilt and run from reset on 2026-12-20/21; it reached
  READY at cycle 858,624 with the exact question and `prompt_tokens=8`, then
  reached `A2_CYCLE 5200000` before being paused at user request on 2026-12-21
  (snapshot in `results/final-2026-12-16/sim/icarus-sdf-pause-2026-12-21-*`;
  host task disabled). Full 11-token completion still pending.
- Auxiliary zero-delay Verilator gate-level run of the same final netlist and
  corrected SDRAM init files completes the full 11-token chat (status=0,
  tokens `[67,69,84,97,90,56,71,51,82,8,4]`, cycle 10,686,632); transcript in
  `results/final-2026-12-16/sim/verilator-gate-chat-console.txt`.
- Interactive RTL ablations (baseline/no_q5_fast/no_q22_fast/no_inline/
  optimized) are in
  `cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17/`,
  with pre-measurement predictions in `results/ablation-predictions-2026-12-17.md`;
  NanoChat per-token timing table in `results/nanochat-timing-table.json`.
- B1 hand calculations: `scripts/b1_hand_calc.py` generates
  `results/b1_hand_calculations.json` (logic effort per stage, Elmore RC, and
  alpha*C*V^2*f vs power report); report B/C/D and four one-point SVG figures
  are in `report/`.
- Submission self-check: `python3 cpu/submission/scripts/verify_submission.py`
  (also generates `results/submission_verification.json`).
- A1/A2 baseline evidence summary: `results/a1_a2_evidence.json`.
- CPU power summary: `results/cpu_power_summary.json`.
- CPU D.1 full 1000-case before/after RTL replay (2026-12-19):
  `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/` with raw
  `raw/{baseline,optimized}_console.log`, `cpu-1000-rtl.json` and
  `provenance.json`.  Both arms match golden 1000/1000; per-case cycle geomean
  1.34205x (+34.20%; P1 1.18770x, P2 1.42127x, P3 1.42945x), 999 faster /
  1 slower (`P1-MINI-29` seed 2, -6.88% speedup).
- CPU full 1000-case routed-netlist matrix (2026-12-20):
  `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/` runs both
  scalar-kernel arms on the same final A2 routed netlist `6_final.v` (zero-delay
  Verilator functional gate simulation with the final routed SRAM/SDRAM models
  and 13 ROM banks generated from each arm's exact scalar-1000 firmware).  Both
  arms match golden 1000/1000; every gate case has the same cycles/instructions/
  ibus/dbus counters as the RTL replay; per-case cycle geomean 1.34205x.  Raw
  transcripts, SHA-256 sums, metadata and provenance are under
  `results/cpu-1000-gate/`.  This closes the four-location CPU A2 matrix
  (baseline/optimized RTL + baseline/optimized routed netlist) and supplies the
  full D.2 RTL+routed-netlist correctness/speedup evidence; the Icarus SDF full
  11-token timing run is still pending and is not claimed.
- CPU A3.2 extra open-question probes (same optimized interactive RTL):
  `cpu/optimizations/p3-cpu-fast-numeric/interactive/results/open-probes-cpu.json`
  and `.txt` (`根号5等于几？` honest fallback, `你好吗？`/`你是谁`/`一加一？`
  reasonable answers, `3+4是多少？` honest failure recorded).
- Unified entry: repo-root `setup_and_reproduce.sh` (invokes the upstream
  tool installer when base tools are missing, then `reproduce_all_evidence.sh`;
  `SKIP_GPU=1` CPU-only); CPU 1000-case replay entries
  `cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh` (RTL) and
  `tools/run_cpu_1000_gate.sh` (final A2 routed netlist).

## Known gaps to close

1. Icarus SDF full 11-token chat completion and timing-violation count
   (restarted in host `/home/ywt/cpu-resignoff/a2/sim_final_fixed/` with fixed
   `tb_sdf.sv`; still running at snapshot, only first console byte cycle 4532
   recorded).  GDS merge is still blocked on host by missing KLayout/ROM-bank
   GDS; routed DEF/netlist/SPEF/SDF/SDC and OpenROAD DRC/antenna evidence exist.
2. Final A2 new-netlist activity power replay is not yet run (power summary
   still quotes the baseline physical-top `p3-seed01` SAIF report and clearly
   labels the A2 replay as unmeasured).  Single-question D.3 ablations and D.4
   per-token/first-token/whole-session measurements are in the report.
3. Clean-machine end-to-end tool installation / one-command validation (the
   current combined entry runs on the prepared WSL host; upstream install is
   `gpu/sources/scripts/install_and_run_p1_p4.sh`).
