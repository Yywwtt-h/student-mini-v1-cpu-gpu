# Post-route gate-level replay (D.2 evidence, representative scope)

## What was run

1. The frozen routed physical netlists in `gpu/assets/physical/`
   (`top/6_final.v.gz`, `vortex_physical_top_q0..q3/6_final.v.gz`) were
   decompressed and compiled with `tools/gatesim` (`tools/gate_replay_compile.sh`):
   top module `vortex_physical_top`, 695,257 nets, 566,226 logic elements,
   126,183 flops, 37 OpenRAM macro instances, 419,920 instances simulated,
   0 undriven nets.
2. The mapped RTL boundary used by the release parent was reconstructed from
   `gpu-macro-boundary/f684…` with `pipeline_icache()` (icache latency 3) and
   the timing-boundary patch (FMA split + registered perf pending-read delta)
   plus the bus-fault adapters. With the original scalar source this boundary
   reproduces the frozen release baseline exactly:
   - ordinal 660: **211,720 cycles / 18,856 instructions** (frozen: 211,720 / 18,856)
   - ordinal 670: **393,003 cycles / 35,822 instructions** (frozen: 393,003 / 35,822)
   `project-banked.v` SHA-256: `bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`.
3. The optimized kernel (final patch 0001) was run on that boundary with the
   port recorder (`tools/gate_replay_run.py`), producing cycle-accurate port
   traces for P3 ordinal 660, P1 ordinal 0 and P2 ordinal 330. Later the
   P3+P2 final scalar source (`a2004597…9089d`, patch 0003) was also replayed
   with the same activity-trace producer on the same boundary for P2 ordinal
   330 (`gpu-activity-rtl/4d8aded8…`, trace SHA-256 `a0aef4dd…583b`), producing
   the fourth row below (trace-wrapper teardown exit `-11` after complete
   port trace; gatesim checked all 112,338 cycles).
4. Each trace was replayed on the full hierarchical routed gate netlist
   (`tools/gatesim` + the five `[1:0]`→`[0:1]` memory-port declaration
   corrections used by release gate power replay), comparing qualified output
   ports every cycle and checking no simulation races.

## Results (post-route gate netlist vs optimized RTL port trace)

| Operator / source | Ordinal | RTL cycles | Gate cycles | Checked output cycles | Mismatched cycles | Races | Macro R/W conflicts | gatesim s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| p3 (P3 build) | 660 | 95,544 | 98,923 | 98,915 | **0** | 0 | 896 | — |
| p1 (P3 build) | 0 | 104,093 | 107,522 | 107,514 | **0** | 0 | 792 | — |
| p2 (P3 build, pre-0003) | 330 | 112,134 | 115,563 | 115,555 | **0** | 0 | 792 | 464.52 |
| p2 (P3+P2 patch 0003 final source `a200…9089d`) | 330 | 108,939 | 112,346 | 112,338 | **0** | 0 | 756 | 131.85 |

The fourth record was generated after the P2 patch existed: port trace from
the P2-final activity-trace work (`4d8aded8…`, boundary
`bf9002…fa03`, transcript output bits match golden) replayed through the same
routed top + four block netlists: 0 mismatched cycles, 0 races, 756 macro
R/W conflicts. The activity-trace wrapper exited `-11` during teardown after
writing the complete port-trace (`E 112346`) and printing the matching
STUDENT_GPU output (`108,939` cycles / `9,380` instructions); gatesim still
checked all 112,338 cycles. Raw log:
`gpu/evidence/raw/gate-replay/replay-p2-0330-p2patch.log`.

All sampled records match every checked output cycle on the routed top +
four block netlists (with OpenRAM behavioural models), and the optimized RTL
outputs/tokens match the frozen golden records. Evidence JSON:
`results/gate-replay.json`. Program build log / artifacts and raw traces stay
in WSL under `/home/ywt/gpu-resignoff/gate-replay/` and the activity work dir.

## Scope limitation (strict D.2 status)

- This is **representative** gate-level replay (P1/P2/P3 original records plus
  the P2 patch-0003 final-source ordinal 330 record = 4 rows), not the full
  1000-record post-route replay required for a strict D.2 "all questions on
  RTL and post-route netlist" claim. The older P2 ordinal 330 gate replay took
  464.52 s for 115,555 checked cycles; the new P2-final record took 131.85 s
  for 112,338 checked cycles (`replay-p2-0330-p2patch.log`). Even at 2–8 min
  per record, 1000 records would require tens to >100 hours serial plus RTL
  trace generation; the full matrix was not run in this pass.
- Hardware RTL/netlist and clock are unchanged by the optimization (software
  device-kernel change only); no new timing/DRC/antenna signoff is triggered,
  and the frozen physical signoff (setup +0.090 ns, hold +0.178 ns, DRC 0,
  antenna 0) remains the hardware signoff record.
- The full optimized-RTL replay (1000/1000 correct) is recorded separately in
  `results/metrics.json`; D.2 still lacks the complete post-route netlist
  matrix and should be treated as partial until that is generated.
