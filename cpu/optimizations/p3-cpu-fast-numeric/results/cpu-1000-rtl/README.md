# CPU full 1000-case RTL replay (P3 fast-numeric scalar kernel)

Date: 2026-12-19

This directory records a **same-RTL, same-toolchain before/after replay of all
1000 CPU cases** on the VexRiscv_Full_4k RTL target (P1/P2/P3, seeds 1-10).
Both arms use the delivered `cpu/sources` snapshot copied to a scratch WSL tree,
the same upstream LiteX BIOS plus scalar session kernel, and the same Verilator
5.032 / riscv64-unknown-elf-gcc 14.2.0 toolchain. Only
`software/student_mini_scalar.c` changes between the two arms.

## What changed

The CPU P3 fast-numeric cut is extended from the Native Nano expert path to the
1000-case scalar operator kernel (`software/student_mini_scalar.c`):

- Q5.11/Q10.22 FP32 scale decoded once per operator call instead of per element;
  Q5.11 uses direct power-of-two shift+RNE, Q10.22 presaturates then uses the
  32-bit RV32M divide (same algebra as the Nano patch).
- Online-softmax `update`/`merge` use exact `rne_32768()` shift+RNE instead of
  the 64-bit software divide/remainder pair for the fixed denominator 32768.
- P3 gate/up dot products are fused in one loop to reuse the activation row.
- BF16 output rounding is inlined (`mini_bf16_rne`).

Patch: `../../patches/0003-p3-cpu-fast-numeric-scalar-kernel.patch`
SHA-256 `07f88b96c23c6292a10ca4a3cba1a880c03eddaebef7de21a8f98d90964dd4dc`;
optimized source: `../../software/student_mini_scalar.c`
SHA-256 `0b14ca3318f37560ae4a6e33d5409e521dd04915aa539d7fb853e0450561071b`;
baseline source: `cpu/sources/software/student_mini_scalar.c`
SHA-256 `9df7244eb3077dca32dec59da773c26f8df2efc1824530144435ab6c0098e37f`.
CPU RTL and `release/` were not modified.

## Results (per-case cycles, uniform geometric mean over 1000 cases)

| Slice | Cases | Baseline cycles sum | Optimized cycles sum | Cycle geomean speedup | Instructions change | I-bus bytes change | D-bus bytes change |
|---|---:|---:|---:|---:|---:|---:|---:|
| All 1000 | 1000 | 41,400,352 | 27,900,930 | **1.34205× (+34.20%)** | -34.96% | -24.89% | -51.75% |
| P1 | 330 | 6,942,163 | 5,666,881 | **1.18770× (+18.77%)** | -13.93% | -28.99% | -38.00% |
| P2 | 340 | 11,183,015 | 7,118,454 | **1.42127× (+42.13%)** | -33.36% | -17.85% | -66.46% |
| P3 | 330 | 23,275,174 | 15,115,595 | **1.42945× (+42.94%)** | -42.97% | -25.83% | -44.52% |

- Arithmetic mean speedup 36.33%, median 34.16%, min -6.88%, max +144.12%.
- Faster cases: 999; equal: 0; slower: 1.
- Single slower case: ordinal 281 = `P1-MINI-29` seed 2 (`scale-negative-inf`,
  status `NUMERIC_ERROR` early return): 1,300 -> 1,396 cycles (-6.88%).  It
  executes the same 591 instructions but a slightly different early-return code
  layout adds D-bus/cache traffic; reported in full in `cpu-1000-rtl.json`.
- Correctness: baseline and optimized outputs/status/primitive/selection match
  frozen golden `cpu/assets/data/golden/vectors.jsonl` **1000/1000** each, and
  optimized matches the frozen `cpu/assets/data/records/cpu.jsonl` baseline
  record fields 1000/1000 (cycles were not compared).

## Scaffold, raw logs and provenance

- `raw/baseline_console.log`, `raw/optimized_console.log`: complete
  `STUDENT_CPU ordinal=...` + `STUDENT_CPU_COMPLETE count=1000` transcripts
  (raw evidence; SHA-256 in `raw/SHA256SUMS`).
- `baseline/completion.json`, `optimized/completion.json`: build/run completion
  records (`target_run_complete=true`, `records_expected=1000`, build ~60 s,
  run 128 s baseline / 109 s optimized after build).
- `baseline/input-manifest.json`, `optimized/input-manifest.json`: input-only
  image manifests binding the golden vectors and scalar source hashes.
- `baseline/inputs.json`, `optimized/inputs.json`: RTL/program input bindings.
- `provenance.json`: source/patch/log/binary SHA-256 table, toolchain versions
  and note on the scratch BIOS scaffold.
- `cpu/submission/scripts/analyze_cpu_1000_rtl.py`: parses both transcripts,
  verifies golden equality and computes all statistics -> `cpu-1000-rtl.json`.
- `../../tools/run_cpu_1000_rtl.sh` and `../../tools/scalar_mini_bios.Makefile`:
  reproduce the scratch build/replay (requires the prepared WSL LiteX venv and
  generated VexRiscv/LUT files documented in the script header).

### Honest boundary / discrepancy with frozen `cpu.jsonl`

The delivered minimal snapshot omits three historical smoke-hook C files
(`nano_control_smoke.c`, `nano_session.c`, `cpu_operator_b0.c`) that the generic
`cpu/sources/integration/litex/bios/Makefile` lists.  The scratch
`scalar_mini_bios` Makefile reuses the locked upstream BIOS plus
`student_mini_session.o`, `student_mini_scalar.o`, `operator_scalar.o`; both
arms use it identically.  The frozen `cpu.jsonl` pre-optimization records were
produced by an earlier full BIOS binary, so their absolute cycles differ from
the fresh baseline (frozen/fresh geomean 1.15387×; outputs/status match
1000/1000).  For the D.1 comparison the report uses the internally consistent
fresh baseline-vs-optimized pair above; as a cross-check against frozen
`cpu.jsonl` cycles the ratio is 1.54855× geomean.  This discrepancy and the
single slower case are reported, not hidden.
