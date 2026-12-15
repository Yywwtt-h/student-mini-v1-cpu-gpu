# GPU P3 fast-numeric optimization

This directory records a GPU-only P3 optimization for the mapped Vortex RTL
replay of the 1000-record `student_mini` workload. It changes the device P3
kernel path in `software/student_mini_scalar.c`; it does not change the CPU
path, test inputs, golden vectors, clock, or the GPU hardware RTL/netlist.

## Summary

- Patch: [`patches/0001-p3-gpu-fast-numeric.patch`](patches/0001-p3-gpu-fast-numeric.patch)
- Design and correctness argument: [`design.md`](design.md)
- Host equivalence: **16,501,000 comparisons, 0 failures**
  ([`results/host-equiv.txt`](results/host-equiv.txt))
- Full GPU P3 RTL replay (330 records = 33 cases × 10 seeds, counter classes
  0/4/7): see results below / [`results/metrics.json`](results/metrics.json)
  and [`results/metrics.csv`](results/metrics.csv).

## What changed

The GPU device build maps `course_int32_scale_to_q5_11`, `course_silu_q11`,
`course_q22_requantize_int8`, and their rounding/sign-magnitude helpers in
`integration/vortex/platform_full.cu` to deliberately `noinline,optnone` B0
functions. The P3 row loop calls them 16 times per intermediate directly from
`student_mini_scalar.c`.

The patch adds a device-only P3 fast path that:

1. decodes `input*gate`, `input*up`, and `intermediate` scales once per record;
2. keeps exact Q5.11/Q22 RNE and saturation semantics while replacing the
   generic rounding loops with exact shift+RNE (power-of-two significands) or
   one RV32M 32-bit divide (other valid scales) instead of 64-bit software
   division;
3. inlines the exact SiLU Q11→Q6 clamp/RNE/LUT operation;
4. keeps the original compact byte `dot()` loop (an ablation of packed
   32-bit loads/hoisted x was ~10% slower; see Results).

Host/CPU code and P1/P2 branches stay on the original scalar source.

## Results

### Measured GPU RTL replay (all 1000 records, baseline `e27a…` → optimized `3a91…`)

Baseline `e27a…` is the same-toolchain mapped-core RTL replay documented as
1000/1000 PASS (`0.92×` frozen release cycles), so baseline and optimized are
compared under identical toolchain, clock and input conditions. Frozen release
P3 mean cycles are 298,378.2; the optimized replay mean is 116,356.7.

| Operator | Records | Geomean speedup | Min / max speedup | Mean cycles baseline → optimized | Mean instructions baseline → optimized |
|---|---:|---:|---:|---:|---:|
| p1 | 330 (class 0) | **1.00328×** (+0.33%) | 1.00091× / 1.00914× | 102,385 → 102,167 | 9,542.3 → 9,539.9 |
| p2 | 340 (class 0) | **1.00286×** (+0.29%) | 1.00069× / 1.00832× | 118,338 → 118,139 | 11,211.7 → 11,208.4 |
| p3 | 330 (classes 0/4/7) | **1.96031×** (+96.03%) | 1.00780× / 2.66841× | 273,794 → 116,357 | 27,002.8 → 10,956.3 |
| **all 1000** | **1,000** | **1.25129×** (+25.13%) | 1.00069× / 2.66841× | 164,374 → 112,280 | 15,871.9 → 10,574.6 |

- **P3 valid records (250 = 25 cases × 10 seeds):** geomean **2.4252×**
  (min 2.1571×, max 2.6684×); mean cycles 353,154 → 145,403; mean
  instructions 35,075 → 13,894 (**2.5218×** fewer).
- **P3 error records (80: 20 BAD_DESCRIPTOR, 50 NUMERIC_ERROR, 10 BUS_ERROR):**
  geomean 1.00808×; unchanged validation/status outputs, cycles dominated by
  fixed kernel startup (25,793 → 25,586).
- **Correctness:** `records_measured=1000`, `mismatches=[]`,
  `class_drift=[]`; every optimized output is bit-identical to baseline/golden,
  and P3 counter classes 0/4/7 agree on output, instructions and cycles.
  P3 runs: 990/990 complete; 5 transient startup-crash retries were handled by
  the official runner and every retried record completed (no failures).
- **Memory traffic (P3, measured via classes 4/7):** D-cache accepted 8-byte
  requests 1,145,696 → 920,728 (**−19.64%**, cache bytes 9.17M → 7.37M);
  external accepted 64-byte blocks (DMA bytes) 9,551,232 → 9,243,392
  (**−3.22%**). P1/P2 traffic counters were not re-measured (`没有测`); their
  cycle/instruction counts above are from class 0.
- **Costs:** no problem slowed down; the worst ratio is 1.00069× (P2), i.e.
  every one of the 1,000 records is at least 0.069% faster. Hardware RTL/
  netlist, clock, area and power are unchanged (software device-kernel change
  only); physical signoff was not re-run for this software-only change. A
  gate-level netlist replay of the optimized kernel was not run in this step.

### Ablation (sampled P3 records, class 0)

| Variant | Ordinal 660 cycles | Ordinal 670 cycles |
|---|---:|---:|
| Baseline | 194,453 | 360,474 |
| Packed loads/hoisted x only (original numeric helpers) | 199,208 (slower) | 369,587 (slower) |
| Fast numeric only (final patch) | **89,507** | **149,262** |
| Fast numeric + packed loads/hoisted x | 97,828 | 165,679 |

The final patch keeps the original `dot()` loop and uses only the fast numeric
path; the packed-load/hoist variant was dropped after the ablation showed it
regressed cycles by ~10%.

## Reproduction

See [`tools/reproduce_gpu_p3.sh`](tools/reproduce_gpu_p3.sh) and the WSL
environment notes in [`design.md`](design.md). Host-only equivalence test:

```bash
wsl -e bash gpu/optimizations/p3-gpu-fast-numeric/tools/run_fast_equiv.sh \
  /home/ywt/gpu-resignoff/sources \
  /home/ywt/gpu-resignoff/p3-gpu-orig/student_mini_scalar.c \
  /home/ywt/gpu-resignoff/sources/software/student_mini_scalar.c \
  /home/ywt/gpu-resignoff/sources/build/student-mini/input-images/32e74b59856919a902622148505d6a3ed35c675224b550139181b5824fb1b921/inputs.bin \
  50000
```

## Files

```text
gpu/optimizations/p3-gpu-fast-numeric/
  README.md
  design.md
  patches/0001-p3-gpu-fast-numeric.patch
  results/host-equiv.txt
  results/metrics.json / metrics.csv / provenance.json
  tools/collect_p3_metrics.py
  tools/test_fast_equiv.c / fast_compat.h / run_fast_equiv.sh
  tools/reproduce_gpu_p3.sh
```
