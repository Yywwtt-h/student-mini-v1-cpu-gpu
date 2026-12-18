# P2 GPU fast-numeric optimization — pre-registered prediction

**Written before any P2 source change.** Parent GPU commit: `5925c85`
(`p3-fast-numeric` branch). This file and `prediction.json` are committed
before the P2 patch exists; the later implementation/measurement must be
compared against these numbers, not retrofitted.

## Experimental scope

- Platform: GPU-only mapped Vortex RTL replay of the 1000-record
  `student_mini` workload, restricted to the 340 P2 records (34 cases × 10
  seeds).
- Unchanged: CPU/host path, inputs, golden vectors, clock (10 ns), P3/P1
  semantics, hardware RTL/netlist, model weights.
- Baseline: frozen release records in `gpu/assets/data/records/gpu.jsonl`
  (SHA-256 `bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee`)
  and the same reconstructed release boundary as the P3 experiment
  (`project-banked.v` SHA-256
  `bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`).
- Comparison condition: same boundary, clock, record, seed and input SHA;
  all 340 P2 outputs/statuses must remain bit-identical to baseline/golden.

## Planned change (to be implemented only after this commit)

Device-only P2 path (`#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)`,
`op == 2` valid records):

1. **Decode the score scale once** (`real(p,21)`) and convert each token's
   `dot(...)` result with an inlined exact Q5.11 conversion matching
   `course_int32_scale_to_q5_11` (same scale validation, exact RNE,
   saturation status, and sign handling). The generic device helper is
   `noinline,optnone` and internally invokes two further `noinline,optnone`
   helpers.
2. **Inline the exact negative exponential Q1.15 helper** used by P2
   `update`/`merge`: clamp `delta_q5_11` to `[-32768, 0]`, inline the exact
   Q11→Q6 round-to-nearest-even, read `gpu_exp_lut_device[index + 1024]`.
   Keep the same P2 chunk/split ordering and merge semantics by using
   dedicated P2 device update/merge functions; leave P1/P3 unchanged.
3. **Fixed-shift RNE for the Q15 update/merge terms**: replace
   `rne(x, 32768)` in the P2 device update/merge loops with an exact
   shift-15 RNE helper (same sign-magnitude, tie-to-even behavior). This is
   expected to be neutral or a small upside and is **not** credited in the
   numeric prediction below.

Not changed in this experiment: the final dynamic-denominator
`rne(total.value[j]*65536, total.sum)`, sorting/attention order, BF16 output,
validation/error paths, or memory traffic.

## Prediction formula and numbers

Per valid P2 record with `rows = shape.query`, `n = shape.length`,
`splits = shape.splits`:

- `N_q5 = rows * n` Q5.11 conversions.
- `N_exp = 2 * rows * (n - 1)` exponential helper calls (chunk boundaries and
  merges collapse to this count for P2's chunking scheme).
- Error/early-exit records (`BAD_LENGTH`, `BAD_DESCRIPTOR`, `NUMERIC_ERROR`,
  `BUS_ERROR`) execute no P2 loop and are predicted to be unchanged.
- Conservative instruction-saving assumptions:
  - 35 instructions per Q5.11 conversion (replacing the `noinline,optnone`
    generic helper and its two nested noinline helpers with an exact inline
    shift/RNE path; compare P3 measured 16,110 instructions saved per valid
    P3 record).
  - 20 instructions per exponential call (removing the nested
    `noinline,optnone` Q11→Q6 helper call chain).
  - Fixed-shift RNE: **0 instructions credited**.
- Cycle transfer ratio: **10.71 cycles per removed instruction**, taken from
  the observed P3 valid-record result:
  `(298,378 - 125,772) / (27,002.8 - 10,892.7) = 10.71`.
- Predicted cycle reduction:
  `Δcycles = 10.71 * (35 * N_q5 + 20 * N_exp)` for valid records, `0` for
  error records.
- Predicted new cycles: `max(1, baseline_cycles - Δcycles)`; predicted
  speedup = `baseline_cycles / predicted_cycles`.

### Predicted aggregates (340 P2 records)

| Metric | Predicted value |
|---|---:|
| Geomean speedup, all 340 records | **1.01812×** (+1.81%) |
| Geomean speedup, 260 OK records | **1.02376×** (+2.38%) |
| Minimum predicted speedup | 1.00000× (error records unchanged) |
| Maximum predicted speedup | **1.03756×** |
| Example `P2-MINI-04` (n=5, splits=2, baseline 150,459) | 150,459 → 146,871 cycles (**1.02443×**) |
| Example `P2-MINI-05` (n=8, splits=4, baseline 192,016) | 192,016 → 186,018 cycles (**1.03224×**) |
| Example `P2-MINI-34` (rows=2, n=8, splits=4, baseline 357,439) | 357,439 → 345,444 cycles (**1.03472×**) |

Per-record predictions are in `prediction.json` (generated from the frozen
baseline metrics before the patch). The tolerance for accepting the model is
not used to change the prediction; after measurement, every deviation is
reported in the report, including why it occurred.

## Secondary expectations (directional, not scored as exact numbers)

- P2 instruction count should drop proportionally to `N_q5` and `N_exp`;
  cycles should drop in the same direction if the removed helper chains
  dominate.
- Hardware area unchanged (software-only device kernel change). Code/instruction
  footprint may change; gate-level power/energy is not part of this P2
  prediction and will be reported separately as measured or `没有测`.
- The optimization must not change any frozen P2 output or error status.
