# P2 GPU fast-numeric optimization (pre-registered prediction + measured RTL)

This directory records a **device-only** P2 fast-numeric optimization for the
mapped Vortex RTL replay and its pre-registered prediction/measurement
comparison. Hardware RTL/netlist, clock, inputs, golden vectors, and the CPU/
host path are unchanged. The patch is applied on top of the P3-patched device
source (`parent-student_mini_scalar.c`, SHA-256
`9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9`).

## Summary

| Item | Value |
|---|---|
| Prediction commit (written before any P2 source change) | `73dc085` (`PREDICTION.md`, `prediction.json`) |
| P2 patch | `patches/0003-p2-gpu-fast-numeric.patch` SHA-256 `738fcb8d653af2a4f83b10b57e8c2a753abcfdcadb0f07870584cc5f5394cf5f` |
| P2 final scalar source | `student_mini_scalar_p2.c` SHA-256 `a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d` |
| Verified records | 340/340 P2 records × counter classes 0/4/7 = 1020 complete runs; plus a single-build full 1000-record × classes 0/4/7 run on the same P3+P2 source (`results/full1000-metrics.json`) |
| Mismatches / class drift | `0` / `0` (all outputs bit-identical to frozen baseline and golden) |
| Measured geomean speedup, all 340 | **1.10855×** (predicted 1.01812×) |
| Measured geomean speedup, 260 OK | **1.13838×** (predicted 1.02376×) |
| Min / max measured speedup | 1.01603× / 1.23336× |
| Mean cycles (340) | 129,366.55 → 113,906.76 (−5,256,327 total; −11.95% mean) |
| Mean instructions (340) | 11,211.66 → 9,770.02 (−490,160 total; −6.87% mean) |
| Hardware area / physical signoff | unchanged (software-only device kernel change); frozen release physical PASS is the hardware record; new physical signoff not run |
| Optimized gate-level power/energy | **没有测** (not measured; functional post-route gate-level equivalence for all 1000+1000 optimized/baseline records is now complete with 0 mismatches / 0 races in `results/gate-matrix.json`, but no new power SAIF/signoff was measured) |

## What changed

The GPU device build maps `integration/vortex/platform_full.cu` numeric helpers
to `noinline,optnone` functions. For `op == 2` valid records only, the patch adds
a device-only P2 branch that:

1. decodes `real(p,21)` (score scale) once per record with
   `p3_decode_scale` and converts each token score with an inlined exact
   Q5.11 helper `p3_scale_to_q5_11` (same validation, RNE and saturation as
   `course_int32_scale_to_q5_11`);
2. replaces the P2 update/merge calls with `p2_update`/`p2_merge`, which inline
   the exact negative exponential Q1.15 helper (`p2_exp_neg_q15`, same
   `delta` clamp `[-32768,0]`, Q11→Q6 RNE and LUT read as
   `course_exp_neg_q15`/`course_gpu_exp_neg_q15`) and use a fixed-shift RNE
   (`p2_rne_shift15`, exact sign-magnitude tie-to-even) instead of
   `rne(x,32768)`.

P2 chunk/split ordering, final dynamic-denominator `rne(total.value[j]*65536,
total.sum)`, BF16 output, validation/error paths, P1/P3 paths, and host/CPU code
are unchanged. The pre-registered prediction credited 35 instructions per Q5.11
conversion, 20 per exponential call, and 0 for the fixed-shift RNE; cycle
transfer assumed 10.71 cycles per removed instruction from the P3 result.

## Prediction vs measured (B2.1 / B2.2)

Prediction files were committed in `73dc085` before any P2 code existed:
`Δcycles = 10.71 × (35 × N_q5 + 20 × N_exp)` for valid records, `0` for error
records, with `N_q5 = rows*n` and `N_exp = 2*rows*(n-1)`.

| Metric | Predicted | Measured | Deviation |
|---|---:|---:|---|
| Geomean speedup, all 340 | 1.01812× | **1.10855×** | measured/pred = 1.08882× (speedup excess +8.9% relative) |
| Geomean speedup, 260 OK | 1.02376× | **1.13838×** | +11.2% relative |
| Min / max speedup | 1.00000× / 1.03756× | 1.01603× / 1.23336× | errors gain ~1.6% from code layout; max 1.23336× on `all-zero` |
| Total saved instructions (340) | 93,450 | **490,160** | measured is 5.245× the prediction |
| Cycle / saved instruction (valid) | 10.71 | median 10.687, total 10.649 (range 10.31–13.01) | cycle transfer model matches; instruction savings were underestimated |

Full per-case side-by-side table: `results/comparison.md` and
`results/comparison.json`; per-record rows with seed/input SHA:
`results/metrics.json` / `results/metrics.csv`.

### Single-build full 1000-record check on the final P3+P2 source

After the 340-record P2 run, the remaining P1/P3 ordinals were replayed in the
same work tree with the same P2 final binary (runner `CLASSES=(0,4,7)`;
already-complete P2 records reused; all four shards finished `incomplete=0`).
`results/full1000-metrics.json` (collected by the P3 collector with
`--operator all` against frozen baseline/golden) reports:

- `records_measured=1000`, `mismatches=[]`, `class_drift=[]`; all 1000
  outputs/statuses bit-identical to frozen baseline and golden.
- All 1000 geomean **1.31368×** (valid 770 **1.41790×**); operators:
  P1 **1.03856×** (330), P2 **1.10855×** (340), P3 **1.97931×** (330).
- Mean cycles 179,371.84 → 115,586.89 (total 179,371,840 → 115,586,893,
  −35.56%); mean instructions 15,871.86 → 9,971.83; D-cache 8-byte requests
  1,920,863 → 1,565,366 (−18.5%); DMA 64-byte blocks bytes 27,078,912 →
  25,216,640 (−6.9%).
- Caveat: the P2 patch only changes the device `op==2` branch. P1's source
  path is unchanged, yet the final P3+P2 build gives P1 1.03856× vs
  P3-only build's 1.00680× (P1 mean instructions 9,542.3 → 9,218.7 vs
  P3-only 9,539.8), a compiler inlining/code-generation shift from adding the
  P2 functions/branch (≈365 instructions saved per query row; outputs remain
  bit-exact). P3's 1.97931× vs 1.97605× is likewise a small code-layout
  shift. These are reported as build/codegen effects, not new P1/P3
  algorithm changes. Provenance: `results/full1000-provenance.json`.

### Why the measured speedup is much larger than predicted

The prediction's **cycle-per-instruction ratio was accurate** (measured total
5,219,907 cycles saved / 490,170 instructions saved = 10.649 vs 10.71
predicted; median per-record 10.687). The deviation comes from heavily
underestimating how many instructions the baseline `noinline,optnone` helper
chains execute. Post-hoc diagnostic variants (built and run **after** the
prediction/measurement only to explain the deviation; not used to change the
prediction) isolate the causes on 10 representative ordinals
(`results/posthoc-ablation.json`, script
`tools/collect_p2_ablation.py`; every variant output matches golden and final
P2 output bit-for-bit):

- `A_q5_only`: fast Q5.11 conversion only, baseline `update`/`merge` retained.
- `B_um_only`: baseline Q5.11 conversion only, `p2_update`/`p2_merge` retained.
- `C_exp_baseline_rne`: fast Q5.11 + inline exp, but baseline `rne(...,32768)`
  retained in update/merge (isolates the shift-RNE change).

Measured attribution:

1. **Q5.11 conversion chain:** the baseline call is
   `course_gpu_int32_scale_to_q5_11` (noinline,optnone) which calls
   `gpu_signed_magnitude_i64` (noinline,optnone) and
   `gpu_round_even_u64` (noinline,optnone). Variant A (fast Q5.11 only) saves
   ~253–289 instructions per conversion for typical cases; e.g. ordinal 330
   (`minimum`, one conversion) saves **266** instructions vs the predicted 35,
   ordinal 370 (`four-splits`, 8 conversions) saves **2,202** (~275/conversion),
   and ordinal 990 (`two-query-maximum`, 16 conversions) saves **4,471**
   (~279/conversion). Savings depend on the scale exponent branch of the
   baseline `gpu_round_even_u64` (scale-min ordinal 490: 1,818/5 ≈ 364 per
   conversion; scale-max ordinal 500: 326/5 ≈ 65 per conversion because the
   `shift >= 0` branch skips the rounding helper). This is roughly 7–8× the
   predicted 35 instructions per conversion.
2. **Exponential helper chain:** baseline `course_gpu_exp_neg_q15`
   (noinline,optnone) calls `gpu_round_q11_to_q6` (noinline,optnone) which
   calls `gpu_signed_magnitude_i32` (noinline,optnone). `C − A` instruction
   savings are 54–63 per exponential call across the representative cases
   (e.g. ordinal 370: (3,029−2,202)/14 ≈ 59; ordinal 990:
   (6,126−4,471)/28 ≈ 59), about 3× the predicted 20 instructions per call.
3. **Fixed-shift RNE was not the cause of the upside:** final P2 vs variant C
   (only the RNE implementation differs) is mixed: on n=5–8/16 valid cases
   variant C with baseline `rne(...,32768)` actually uses 44–98 fewer
   instructions and is 600–1,800 cycles faster (~0.4–0.7%) than final P2,
   while on ordinals 330/340 final P2 is 10–19 instructions better. Overall the
   fixed-shift RNE is neutral to slightly negative; the prediction's zero
   credit was reasonable.
4. **Error records (80):** measured geomean **1.01688×** with −10 total saved
   instructions (0 for most cases; −1 for `BAD_LENGTH`) vs predicted 1.00000×.
   The error path executes no P2 loop. Diagnostic variants on error ordinal 570
   give 27,040 cycles (final), 27,251–27,287 (variants) vs baseline 27,492 —
   the variation is code-layout/icache alignment, consistent with the earlier
   P3 run's ~1.7% error-record and ~0.6% P1/P2 layout-only shifts.

In short: the conservative 35/20 instruction-saving assumptions did not match
the actual cost of the three-level `noinline,optnone` helper chains (and the
scale-dependent loop in `gpu_round_even_u64`), while the P3-derived cycle
transfer ratio was sound. The prediction was kept unchanged; the deviation and
its decomposition are reported here.

## Design trade-offs (B2.3): speed, area, power/energy

| Scheme | Measured speed evidence | Hardware area | Power / energy | Cost / disposition |
|---|---|---|---|---|
| Baseline (no fast numeric) | 1.000× reference | baseline | Frozen release power report (same hardware; dynamic 1263.180 mW p1-seed01 across chip, hand-calc wire+pin 273.499 mW) | Slow `noinline,optnone` helper chains; no change |
| **P2 final (this patch)** | Full 340×3 RTL: all 340 **1.10855×**, 260 OK **1.13838×**, min 1.01603×, max 1.23336×; −490,160 instructions | **Unchanged** (software-only device kernel; hardware RTL/netlist/clock unchanged) | **没有测** for optimized kernel dynamic power/energy; no new gate-level power replay | Device code/layout changes shift error-path cycles (~1.7%); fixed-shift RNE slightly loses vs baseline `rne` constant-folding on several cases |
| P2 variant A (`q5_only`) | Post-hoc 10 representative ordinals only (not full 340): e.g. ordinal 370 saved 2,202 instr / 23,275 cycles vs final 2,982 / 31,207; ordinal 990 saved 4,471 / 46,867 vs final 6,028 / 62,226 | Unchanged | **没有测** | Leaves exp/update/merge helper chain cost; simpler subset; not adopted as final because final's full measured matrix is better |
| P2 variant C (fast Q5.11 + inline exp + baseline `rne(...,32768)`) | Post-hoc 10 representative ordinals only: 44–98 fewer instructions and 600–1,800 fewer cycles than final on n=5–8/16 cases (~0.4–0.7% faster); slightly worse on 330/340 | Unchanged | **没有测** | Simpler/faster candidate but changes the pre-registered implementation after measurement and lacks a full 340×3 run; kept as a follow-up candidate, not claimed as final |
| P3 packed-loads/hoisted-x alternative (P3 ablation, ordinal 670) | 165,679 cycles vs numeric-only final 148,753 (+11.4% slower); rejected | Unchanged | **没有测** | More load traffic/instructions; did not help |
| P3 power-of-two fast-path ablation (ordinal 670) | Without Q5 pow2 shift: 163,456 vs final 148,753 (+9.9%); without Q22 pow2 shift: 148,887 (+0.1%, neutral) | Unchanged | **没有测** | Q5 pow2 shift worth keeping; Q22 pow2 shift neutral |

All listed optimization schemes are software-only device-kernel changes, so
logic/hardware area is unchanged and the frozen release physical signoff
applies to the hardware; optimized-kernel dynamic power/energy and new
physical signoff were **not measured** and are not claimed. Functional
post-route gate-level equivalence for the full 1000 optimized + 1000 baseline
records is recorded separately in `GATE-REPLAY.md` and
`results/gate-matrix.json` (0 mismatched cycles / 0 races).

## Provenance and files

- Pre-registration (before P2 code): `PREDICTION.md`, `prediction.json`,
  `gpu/analysis/scripts/make_p2_prediction.py` (commit `73dc085`).
- Source and build: `student_mini_scalar_p2.c`, `parent-student_mini_scalar.c`,
  `patches/0003-p2-gpu-fast-numeric.patch`,
  `tools/build_p2_rtl.sh`, `tools/run_p2_rtl.sh`,
  `tools/collect_p2_provenance.py`, `tools/collect_p2_metrics.py`,
  `tools/collect_p2_ablation.py`, `gpu/analysis/scripts/make_p2_source.py`.
- Results: `results/provenance.json` (build/inputs/patch/source/prediction
  hashes, build boundary `bf9002ed…fa03`, input image `d56e95aa…70ec`,
  functional `38cdefdc…5d14`), `results/metrics.json/.csv`,
  `results/comparison.json/.md`, `results/posthoc-ablation.json`,
  `results/full1000-metrics.json/.csv`, `results/full1000-provenance.json`.
- Reproduction (prepared GPU WSL environment):
  `bash gpu/optimizations/p2-gpu-fast-numeric/tools/build_p2_rtl.sh`, then
  `bash gpu/optimizations/p2-gpu-fast-numeric/tools/run_p2_rtl.sh <shard> 4`
  (repeat shards 0–3), then
  `python3 gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_provenance.py --work <work>`
  and `collect_p2_metrics.py --work <work> --records gpu/assets/data/records/gpu.jsonl --vectors /home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl --prediction gpu/optimizations/p2-gpu-fast-numeric/prediction.json --out-dir gpu/optimizations/p2-gpu-fast-numeric/results`.
- Raw evidence copies: `gpu/evidence/raw/p2/` contains representative P2
  record/transcript logs (ordinals 330, 370, 570, 990 class 0) and
  `all-records.jsonl.gz` (all 1020 P2 `record.json` rows), with hashes in
  `gpu/evidence/raw/SHA256SUMS`.
- Scope limits: P2 RTL replay covers 340 P2 records × classes 0/4/7 on the
  reconstructed release boundary. A representative post-route gate-level
  replay of P2 patch 0003 final source was added for P2 ordinal 330
  (`108,939` RTL cycles / `112,346` gate cycles / `112,338` checked,
  `0` mismatched / `0` races, gatesim `131.85` s; see
  `gpu/optimizations/p3-gpu-fast-numeric/results/gate-replay.json` and
  `GATE-REPLAY.md`). The full 1000-record optimized+baseline post-route gate-level matrix is now complete on the final boundary (0 mismatches / 0 races; see `GATE-REPLAY.md` and `results/gate-matrix.json`). Host/CPU
  code is untouched.
