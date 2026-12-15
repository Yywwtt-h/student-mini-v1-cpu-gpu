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

## Current progress (2026-12-16)

- CPU A2 routed closure is complete: setup WNS +0.0284 ns / hold WNS
  +0.1186 ns (TNS 0), DRC 0, antenna 0, with final SPEF/SDF/netlist/DEF/SDC
  preserved in
  `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/`.
- Icarus SDF annotation is clean: 42,434 timing cells annotated, 0
  unannotated, 0 zero-arc; the full 11-token Icarus SDF run is executing on
  host in `/home/ywt/cpu-resignoff/a2/sim_final/` (long-running).
- Submission self-check: `python3 cpu/submission/scripts/verify_submission.py`
  (also generates `results/submission_verification.json`).
- A1/A2 baseline evidence summary: `results/a1_a2_evidence.json`.
- CPU power summary: `results/cpu_power_summary.json`.

## Known gaps to close

1. CPU A2 full four-location matrix: baseline RTL records exist; baseline
   routed netlist, optimized RTL full 1000-case matrix, and optimized routed
   netlist runs still need to be produced with the same golden comparison.
2. Icarus SDF full 11-token chat run completion and timing-violation count.
   GDS merge is still blocked on host by missing KLayout/ROM-bank GDS; routed
   DEF/netlist/SPEF/SDF/SDC and OpenROAD DRC/antenna evidence exist.
3. CPU D1/D3/D4/D5: extend the single-question P3 result to the full
   1000-case CPU matrix, add per-change ablations, report all three NanoChat
   times, and report area/power/traffic/slowdown costs.
4. Report B/C: finish hand calculations, prediction/measurement pairs,
   trade-off data and understanding sections (working draft in `report/`).
