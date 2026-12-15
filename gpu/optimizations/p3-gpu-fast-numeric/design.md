# GPU P3 fast-numeric path — design

## Scope

The 1000-record GPU RTL replay executes the `student_mini_execute` kernel from
`software/student_mini_scalar.c` on the mapped Vortex core. P3 records run the
same INT8 expert row code as the portable scalar baseline, but the GPU device
build maps the `course_*` numeric helpers in `integration/vortex/platform_full.cu`
to deliberately `noinline,optnone` B0 implementations. This change adds a
GPU-device-only P3 path; host/CPU and P1/P2 code stay on the original source.

## Baseline bottleneck (GPU P3)

For each row (up to 2 rows) and 16 intermediates, the scalar loop does:

1. `dot(x, gate_row, 16)` and `dot(x, up_row, 16)` byte-by-byte (16 iterations
   each, reloading `x` every time);
2. `course_int32_scale_to_q5_11` twice: a noinline/optnone call that uses an
   opaque noinline 64-bit magnitude helper and the generic
   `gpu_round_even_u64` power-of-two loop (recomputing the shift on every
   element);
3. `course_silu_q11` and `course_q22_requantize_int8`: another noinline/optnone
   call pair, again computing a magnitude through an opaque helper and the
   generic rounding loop (or a 64-bit software division for a scale with a
   non-power-of-two significand);
4. a byte-by-byte `dot(intermediate, down_row, 16)` for each of 16 outputs.

On the mapped RTL, a valid 2-row P3 record executes about 35.8k instructions
and 360k cycles (baseline replay). The fixed validation/boot portion of an
invalid record is about 1.7k instructions / 25k cycles.

## Implemented changes (single patch)

`patches/0001-p3-gpu-fast-numeric.patch` modifies only
`software/student_mini_scalar.c` under `#if defined(__HIP_DEVICE_COMPILE__) ||
defined(__CUDA_ARCH__)`:

1. **Scale pre-decode.** Decode `input*gate`, `input*up`, and `intermediate`
   scales once per P3 descriptor into exponent + 24-bit significand (`valid`,
   `exponent`, `sig`), instead of re-parsing float bits inside every element.
2. **Exact Q5.11 conversion without the generic helper.** Keep the same
   64-bit product/RNE semantics for arbitrary valid scales, but:
   - power-of-two scale significands (`sig == 0x800000`) use the exact net
     shift `exponent - 116` with shift+RNE;
   - other significands use one explicit shift+RNE rather than the
     `gpu_round_even_u64` loop.
3. **Exact Q22→INT8 requantization without 64-bit division.**
   - keep the baseline overflow and saturation behavior;
   - pre-saturate with `numerator >= 128*significand` (which is bit-identical
     to the baseline `rounded >= 128/127` saturation boundaries);
   - for `sig == 0x800000` use exact `>>23` + RNE;
   - for any remaining scale use one 32-bit RV32M `divu` (the numerator is
     `< 128*significand < 2^31`) instead of a 64-bit software division.
4. **Inline SiLU Q11→Q6 rounding** with the same clamp/RNE/LUT rules.
5. **Keep the original compact `dot()` byte loop.** An ablation that replaced
   it with four-word packed loads and explicit sign-extension (hoisting the x
   row into registers) made sampled valid P3 records about 10% slower than the
   fast-numeric path despite fewer loads, because the shift/sign-extension
   instruction count and register pressure outweighed the load savings. The
   final patch therefore keeps the original dot loop and makes only the
   numeric-path change.
6. **Validation unchanged.** Status/error checks (including bus-fault status-6
   and invalid-scale status-4) remain before the P3 fast path. Invalid records
   are expected to be unaffected.

## Correctness argument

- Q5.11: the generic path is algebraically identical to the baseline
  `gpu_round_even_u64(product, 1<<r)` where `r = 139-exponent`. For
  `sig == 0x800000`, `magnitude * 0x800000 / 2^(139-exponent)` reduces exactly
  to `magnitude * 2^(exponent-116)`, and the RNE remainder/half comparisons are
  identical after cancelling `2^23`.
- Q22: saturation threshold `128*sig` is exact; below it the numerator fits
  31 bits so 32-bit `divu/remu` is exact. Power-of-two `sig == 0x800000` uses
  an exact 23-bit shift+RNE. Sign and saturation comparisons match the baseline.
- SiLU: same clamp bounds, same Q11→Q6 tie-to-even rule, same ±1024 clamp and
  same `gpu_silu_lut_device` table.
- Dot products: the original `dot()` byte loop is unchanged, so its arithmetic
  order and results are identical.
- Host equivalence test: 1,000 frozen records + 330 P3 records × 50,000 random
  valid scale variants (including non-power-of-two mantissas) = 16,501,000
  comparisons, 0 failures (`results/host-equiv.txt`).
- Full RTL replay: all 1,000 frozen records were replayed on the optimized
  build (P3 with counter classes 0/4/7 and 10 seeds × 33 cases; P1/P2 class 0);
  every output matches the baseline/golden and the three P3 counter classes
  agree on output, instructions and cycles (`results/metrics.json`).

## Ablation (sampled valid P3 records, class 0 cycles)

| Variant | Ordinal 660 cycles | Ordinal 670 cycles | Outcome |
|---|---:|---:|---|
| Baseline (`e27a…`) | 194,453 | 360,474 | 1.000× |
| Dot-only: packed loads/hoisted x, original numeric helpers | 199,208 | 369,587 | ~0.976× (slower) |
| Fast numeric only (final patch) | 89,507 | 149,262 | 2.17× / 2.42× |
| Fast numeric + packed loads/hoisted x | 97,828 | 165,679 | 1.99× / 2.18× |

The numeric conversion/rounding change accounts for the entire speedup; the
packed-load/hoisting idea was dropped after this ablation.

## Why P3 speeds up on the mapped core

The optimization removes most of the executed instructions and the long
dependency chains / function-call overhead of the optnone helpers and generic
rounding loops on valid P3 records. On ordinal 670, instructions fall from
35,822 to 14,292 (2.51× fewer) and cycles from 360,474 to 149,262 (2.42×
faster). It does not change clock, inputs, golden, or hardware netlist; the
GPU physical implementation corresponds to the same mapped Vortex RTL.
Invalid/bad-descriptor/bad-scale records are dominated by fixed kernel startup
and remain essentially unchanged; valid P3 records are the workload target.
