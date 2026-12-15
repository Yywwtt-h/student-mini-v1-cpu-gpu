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

1. **Inline exact Q5.11 conversion** (`p3_scale_to_q5_11`) replacing the
   noinline/optnone GPU helper:
   - a float scale is decoded into validity/exponent/24-bit significand;
   - power-of-two significands (`sig == 0x800000`) use the exact net shift
     `exponent - 116` with shift+RNE;
   - other valid significands use one explicit 64-bit product/shift+RNE rather
     than the generic `gpu_round_even_u64` loop.
2. **Inline exact Q22→INT8 requantization** (`p3_q22_requantize_int8`)
   replacing 64-bit software division/rounding:
   - keep the baseline overflow and saturation behavior;
   - pre-saturate with `numerator >= 128*significand` (bit-identical to the
     baseline `rounded >= 128/127` saturation boundaries);
   - power-of-two `sig == 0x800000` uses exact `>>23` + RNE;
   - any remaining valid scale uses one 32-bit RV32M `divu` (the numerator is
     `< 128*significand < 2^31`) instead of a 64-bit software division.
3. **Keep existing SiLU/BF16/dot paths.** SiLU and BF16 use the existing GPU
   helpers unchanged; the original compact `dot()` byte loop is kept. Ablations
   showed packing tensor loads/hoisting x and a custom SiLU wrapper did not help
   (the packed-load variant was ~10% slower), so they were removed.
4. **Validation unchanged.** Status/error checks (including bus-fault status-6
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
- SiLU and BF16: existing GPU helpers are called unchanged, so their clamp,
  tie-to-even and LUT/BF16-RNE behavior is identical.
- Dot products: the original `dot()` byte loop is unchanged, so its arithmetic
  order and results are identical.
- Host equivalence test: 1,000 frozen records + 330 P3 records × 50,000 random
  valid scale variants (including non-power-of-two mantissas) = 16,501,000
  comparisons, 0 failures (`results/host-equiv.txt`).
- Full RTL replay: all 1,000 frozen records were replayed on the optimized
  build (`ed777c33…`) on the reconstructed release boundary (icache latency 3
  + timing cuts; P3 with counter classes 0/4/7 and 10 seeds × 33 cases; P1/P2
  class 0); baseline frozen cycles/instructions were confirmed by replaying
  the original scalar source on that boundary at sampled ordinals 0, 330, 660
  and 670 (exact matches). Every optimized output matches the baseline/golden,
  and the three P3 counter classes agree on output, instructions and cycles
  (`results/metrics.json`, `mismatches=[]`, `class_drift=[]`).

## Ablation (sampled P3 records, class 0 cycles; outputs all match baseline)

These feature ablations were built and run on the same earlier `ae31…` mapped
boundary; the final 1000-record results above use the reconstructed release
boundary, so absolute cycles differ slightly while the relative feature effects
are directly comparable.

| Variant | Ordinal 660 cycles | Ordinal 670 cycles | Ordinal 660 instr | Ordinal 670 instr |
|---|---:|---:|---:|---:|
| Baseline (original GPU helpers, `ae31…`) | 194,453 | 360,474 | 18,856 | 35,822 |
| Fast numeric, Q5.11 power-of-two shift off | 95,621 | 163,456 | 8,845 | 15,831 |
| Fast numeric, Q22 power-of-two shift off | 88,236 | 148,887 | 7,980 | 14,095 |
| Fast numeric, both power-of-two shifts off | 95,554 | 163,350 | 8,750 | 15,636 |
| **Final patch (`ae31…`)** | **88,191** | **148,753** | **8,036** | **14,211** |

Alternative design ablations (also output-identical, same boundary):

| Variant | Ordinal 660 cycles | Ordinal 670 cycles |
|---|---:|---:|
| Packed loads/hoisted x only (original numeric helpers) | 199,208 (slower) | 369,587 (slower) |
| Fast numeric + packed loads/hoisted x | 97,828 | 165,679 |
| Fast numeric only (kept; original `dot()` loop) | 88,191 | 148,753 |

The main win is replacing the optnone/noinline Q5.11/Q22 helpers and generic
64-bit rounding/division with inlined exact shifts/32-bit divide; the Q5.11
power-of-two shift adds ~8%, the Q22 power-of-two shift is neutral (~0.1%)
because the 32-bit `divu` path is already fast, and packed loads/hoist regressed
cycles by ~10% and were dropped.

## Why P3 speeds up on the mapped core

The optimization removes most of the executed instructions and the long
dependency chains / function-call overhead of the optnone helpers and generic
rounding loops on valid P3 records. On the ablation-boundary ordinal 670
sample, instructions fall from 35,822 to 14,211 (2.52× fewer) and cycles from
360,474 to 148,753 (2.42× faster); on the reconstructed release boundary the
full replay gives 393,003 → 161,603 cycles and far fewer instructions for that
record. It does not change clock, inputs, golden, or hardware netlist; the GPU
physical implementation corresponds to the same mapped Vortex RTL.
Invalid/bad-descriptor/bad-scale records are dominated by fixed kernel startup
and remain essentially unchanged; valid P3 records are the workload target.
