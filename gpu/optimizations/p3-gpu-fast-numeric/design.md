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
5. **Packed tensor loads + hoisted x row.** All 16-byte P3 tensors are
   16-byte aligned; four 32-bit loads replace 16 byte loads per dot16. The x
   row is loaded once per row (four words) and reused by all 32 gate/up dots;
   the 16 intermediates are packed in a 4-word union and reused by all 16 down
   dots. The four byte products per word are accumulated with the same
   integer arithmetic (no overflow at 16 terms).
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
- Dot products: integer addition/multiplication modulo 2^32; all partial sums
  stay within ±262144, so reassociation across four bytes is exact.
- Host equivalence test: 1,000 frozen records + 330 P3 records × 5,000 random
  valid scale variants (including non-power-of-two mantissas) = 1,651,000
  comparisons, 0 failures (`results/host-equiv.txt`).
- Full RTL replay on all 330 P3 records × counter classes 0/4/7 is tracked in
  `results/` (see `README.md`).

## Why P3 speeds up on the server-side mapped core

The optimization cuts executed instructions by roughly half and removes the
long dependency chains / function-call overhead of the optnone helpers and the
generic rounding loops. It does not change clock, inputs, golden, or hardware
netlist; the GPU physical implementation corresponds to the same mapped Vortex
RTL. `P3_MIN`/invalid records are dominated by fixed kernel startup and remain
essentially unchanged; valid P3 records are the workload target.
