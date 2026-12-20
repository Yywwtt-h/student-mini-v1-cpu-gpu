# Post-route gate-level replay (D.2 / A2 evidence)

## What was run

1. The frozen routed physical netlists in `gpu/assets/physical/`
   (`top/6_final.v.gz`, `vortex_physical_top_q0..q3/6_final.v.gz`) were
   decompressed and compiled into a gatesim program:
   `vortex_physical_top`, 695,257 nets, 566,226 logic elements, 126,183 flops,
   37 OpenRAM macro instances, 419,920 instances simulated, 0 undriven nets.
2. **Replay top port order (fixed):** the frozen top netlist declares the six
   per-memory-port vectors as `[1:0]`, while the RTL `vortex_physical_top`
   declares them `[0:MEM_PORTS-1]` = `[0:1]`. The replay trace is the RTL
   MSB-first port concatenation. `tools/prepare_gate_replay_netlist.py` builds
   the replay copy `replay-top.v` from the frozen top and flips all six vector
   declarations (`mem_req_valid_o`, `mem_req_ready_i`, `mem_req_rw_o`,
   `mem_rsp_valid_i`, `mem_rsp_error_i`, `mem_rsp_ready_o`). An earlier replay
   copy changed only five and left `mem_rsp_error_i` as `[1:0]`, which swapped
   the two response-error bits against valid/ready: dma-error scenarios then
   failed at the status read (P1 ordinal 290 cycle 30607, bit 33) in both
   matrices (10 dma-error records per operator). The raw diff, hashes and
   before/after validation are in `gpu/evidence/raw/gate-replay/port-fix/`.
   - corrected replay-top SHA-256: `2d0f51633d1f171398226f643685614aa13f5e2180abf73eb3f787eaddb8ebbe`
   - corrected program-fixed `program.txt` SHA-256: `cd7fc0b9fcf1af9fe869a0fea64d35af65208fa2b9efe22126c0843ba30746f7`
3. **Gate simulator engines:** two independent gate-level replay engines were
   used and cross-checked:
   - `tools/gatesim_eq_readold.cpp` (`gatesim_eq4`, SHA-256
     `48896be08bba243e35e8a070853070bb45a17fb30e0ab527ec751a96f3e89d95`):
     official event simulation with SAIF counters removed, and same-edge
     OpenRAM port-0 write / port-1 read collision ordered read-before-write to
     match Verilator and the frozen behavioural macro model. Official
     write-then-read gatesim fails the Nano trace at cycle 91559; the read-old
     variant checks the truncated 91565-cycle replay with 0 mismatches
     (`gpu/evidence/raw/nano/gate-opt-daf-macro-order/`). This engine produced
     the complete Native Nano replay below and the ordinal-290 cross-check.
   - `vgatesim` (Verilator 5.050 compiled frozen routed top + q0..q3 netlist
     with Liberty-truth-table zero-delay cell models and read-old zero-delay
     OpenRAM macro models; SHA-256
     `9d976a4584053698e00b1f57f66b0a51965daeeb3cb516ddc30d9ed887289b61`):
     used for the full 1000+1000 operator gate matrix. Validation on
     representative normal and dma-error records (opt 0/290/620/950, base 0)
     and cross-check against gatesim_eq4 on ordinal 290 all gave 0 mismatched
     cycles; build/model hashes and validation rows are in
     `gpu/evidence/raw/gate-replay/verilator-engine/build.json`.
4. **Final release-equivalent RTL boundary:** `tools/reconstruct_final_boundary.py`
   rebuilds the mapped boundary from the pinned vendor checkout with the FPU
   sign-cut/initial-difference 57-cycle configuration, signed33 multiplier cut,
   SRAM idle-read hold, icache latency 3, FMA split/perf delta and fault
   adapters (`project-banked.v` SHA-256
   `77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d`). The
   earlier `boundary-icache-timing` copy (`bf9002…fa03`) lacks the
   FPU/multiplier/hold-idle patches and is not source-equivalent to the routed
   netlist for FPU/error paths; its Nano trace failure at cycle 123139 is kept
   in `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/`. The 4 historical
   representative rows in `results/gate-replay.json` use that earlier boundary
   and are superseded by the final-boundary results below.

## Native Nano gate replay (A3.5)

Frozen question `嗨` (selected image `daff2462…`,
golden tokens `[23, 52, 109, 4]`), RTL trace recorded on the final
boundary (`897e48be…`, trace SHA-256
`901cf56ab640106a2df0851c0be104a4c189b5b791acbbf7bbb35e5dbd6962c6`, `E 4511921`,
transcript 4,508,080 cycles / 406,919
instructions, tokens `[23, 52, 109, 4]`), replayed on the routed
top + four block netlists over the complete trace:

| Checked cycles | Mismatched cycles | Races | Macro R/W conflicts | Gate tokens | RTL/golden tokens match |
|---:|---:|---:|---:|---|---|
| 4,511,913 | **0** | **0** | 9,076 | `[23, 52, 109, 4]` | yes |

A 130,000-cycle truncation checked 129,992 cycles with 0 mismatch / 0 races
across the old 123139 failure point before the full run. Evidence:
`results/nano-gate-replay.json`, `NANO.md`,
`gpu/evidence/raw/nano/gate-opt-daf/` (raw transcript, trace, gatesim log,
command, boundary receipt). The full Nano replay used the pre-port-fix
`program/` directory; the Nano trace drives `mem_rsp_error_i = 0` at every
cycle, so old and corrected programs are behaviourally identical for it (the
result JSON records `program_mem_rsp_error_i_or = 0`). Scope: one frozen Nano
question gate-replayed; the other 11 Nano questions remain RTL-only.

## Full operator gate matrix (GPU D.2 / A2)

All 1000 GPU operator records (P3 330 + P1 330 + P2 340) were traced on the
final boundary for both the optimized final source (`a200459…9089d`, work
`2bfcf46a…`) and the original source
(`9df7244…e37f`, work `c12e3bbe…`), then
replayed on the routed top + four block netlists with the Verilator-compiled
`vgatesim` gate engine (frozen routed netlist + Liberty cell models + read-old
zero-delay macro models; port-order-corrected replay top; validation/cross-check
in `gpu/evidence/raw/gate-replay/verilator-engine/build.json`):

| Version | Records | Checked cycles | Mismatched cycles | Races | Macro R/W conflicts | Gate cycles total |
|---|---:|---:|---:|---:|---:|---:|
| optimized | 1000 | 118,969,473 | **0** | **0** | 0 | 118,977,473 |
| baseline | 1000 | 182,766,672 | **0** | **0** | 0 | 182,774,672 |
| **both** | **1000×2** | **301,736,145** | **0** | **0** | — | **301,752,145** |

- `all_complete = True`, total requested 1000+1000.
- Per-record gate cycle speedup: geomean **1.30768×**,
  min 1.01430× / max 2.65100×;
  operators: p1 330 records 1.03735×, p2 340 records 1.10569×, p3 330 records 1.95956×.
- Evidence: `results/gate-matrix.json`, `gate-matrix-optimized.json`,
  `gate-matrix-baseline.json`, `gate-matrix.csv`;
  `gpu/evidence/raw/gate-matrix/` holds both summaries, qualifiers and all
  2000 per-ordinal result rows; WSL scratch ordinals are under
  `/home/ywt/gpu-resignoff/gate-replay/matrix-opt-final-recon/` and
  `matrix-base-orig-recon/`.

## RTL port-trace matrices (final boundary)

The gate matrices consume the final-boundary port traces (class 0,
`run_student_mini_gpu_activity_trace.py` derived producer):

| Version | Work | Traces complete | Outputs match golden | Total RTL cycles | Total instructions |
|---|---|---:|---:|---:|---:|
| optimized | `2bfcf46a…` | 1000/1000 | 1000/1000 | 115,586,893 | 9,971,831 |
| baseline | `c12e3bbe…` | 1000/1000 | 1000/1000 | 179,353,702 | 15,871,858 |

Results: `results/trace-matrix-optimized.json`,
`results/trace-matrix-baseline.json`, `results/trace-matrix-comparison.json`.
All record traces end with `E`; some wrapper runs exit -11 during Verilator
teardown after writing the complete trace and matching `STUDENT_GPU` output
(recorded in the raw transcripts, not hidden).

## Scope / status

- GPU operator post-route matrix: complete 1000 optimized + 1000 baseline
  records, 0 mismatched cycles / 0 races, on the final boundary.
- Native Nano post-route replay: one frozen question complete (0 mismatch / 0
  races); other 11 questions are RTL-only.
- Hardware RTL/netlist and clock are unchanged by the optimization (software
  device-kernel change only); no new timing/DRC/antenna signoff is triggered,
  and the frozen physical signoff remains the hardware signoff record.
- CPU routed-netlist 1000-record matrix remains a separate CPU-submission
  item; this document covers GPU-only evidence.
