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

### Measured GPU RTL replay (all 1000 records, baseline `e27a…` → optimized `2fa0…`)

Baseline `e27a…` is the same-toolchain mapped-core RTL replay documented as
1000/1000 PASS (`0.92×` frozen release cycles), so baseline and optimized are
compared under identical toolchain, clock and input conditions. Frozen release
P3 mean cycles are 298,378.2; the optimized replay mean is 115,893.5.

| Operator | Records | Geomean speedup | Min / max speedup | Mean cycles baseline → optimized | Mean instructions baseline → optimized |
|---|---:|---:|---:|---:|---:|
| p1 | 330 (class 0) | **1.00620×** (+0.62%) | 1.00198× / 1.01616× | 102,385 → 101,962 | 9,542.3 → 9,539.8 |
| p2 | 340 (class 0) | **1.00570×** (+0.57%) | 1.00149× / 1.01592× | 118,338 → 117,929 | 11,211.7 → 11,206.8 |
| p3 | 330 (classes 0/4/7) | **1.96986×** (+96.99%) | 1.01452× / 2.66869× | 273,794 → 115,893 | 27,002.8 → 10,892.7 |
| **all 1000** | **1,000** | **1.25571×** (+25.57%) | 1.00149× / 2.66869× | 164,374 → 111,988 | 15,871.9 → 10,553.1 |

- **P3 valid records (250 = 25 cases × 10 seeds):** geomean **2.4348×**
  (min 2.1920×, max 2.6687×); mean cycles 353,154 → 144,855; mean
  instructions 35,075 → 13,810 (**2.5375×** fewer).
- **P3 error records (80: 20 BAD_DESCRIPTOR, 50 NUMERIC_ERROR, 10 BUS_ERROR):**
  geomean 1.01592×; unchanged validation/status outputs, cycles dominated by
  fixed kernel startup (25,793 → 25,389).
- **Correctness:** `records_measured=1000`, `mismatches=[]`,
  `class_drift=[]`; every optimized output is bit-identical to baseline/golden,
  and P3 counter classes 0/4/7 agree on output, instructions and cycles.
  P3 runs: 990/990 complete; transient startup-crash retries were handled by
  the official runner and every retried record completed (no failures).
- **Memory traffic (P3, measured via classes 4/7):** D-cache accepted 8-byte
  requests 1,145,696 → 893,448 (**−22.02%**, cache bytes 9.17M → 7.15M);
  external accepted 64-byte blocks (DMA bytes) 9,551,232 → 9,055,872
  (**−5.19%**). P1/P2 traffic counters were not re-measured (`没有测`); their
  cycle/instruction counts above are from class 0.
- **Costs:** no problem slowed down; the worst ratio is 1.00149× (P2), i.e.
  every one of the 1,000 records is at least 0.149% faster. Hardware RTL/
  netlist and clock are unchanged (software device-kernel change only); logic
  area is unchanged. **Power and energy were not re-measured (`没有测`)**; the
  frozen physical power report still describes the same hardware netlist but
  the optimized kernel's dynamic power/energy is not measured here. Physical
  signoff was not re-run for this software-only change. A gate-level netlist
  replay of the optimized kernel is not completed for all 1000 records in this
  step.

### Ablation (sampled P3 records, class 0)

Feature toggles on the final source (each sample output matched baseline):

| Variant | Ordinal 660 cycles | Ordinal 670 cycles | Ordinal 660 instr | Ordinal 670 instr |
|---|---:|---:|---:|---:|
| Baseline (original GPU helpers) | 194,453 | 360,474 | 18,856 | 35,822 |
| Fast numeric, Q5.11 power-of-two shift disabled | 95,621 | 163,456 | 8,845 | 15,831 |
| Fast numeric, Q22 power-of-two shift disabled | 88,236 | 148,887 | 7,980 | 14,095 |
| Fast numeric, both power-of-two shifts disabled | 95,554 | 163,350 | 8,750 | 15,636 |
| **Final patch** | **88,191** | **148,753** | **8,036** | **14,211** |

Alternative design ablation (earlier variant):

| Variant | Ordinal 660 cycles | Ordinal 670 cycles |
|---|---:|---:|
| Packed loads/hoisted x only (original numeric helpers) | 199,208 (slower) | 369,587 (slower) |
| Fast numeric + packed loads/hoisted x | 97,828 | 165,679 |
| Fast numeric only (kept; original `dot()` loop) | 88,191 | 148,753 |

The matrix shows the main win is replacing the `noinline,optnone` Q5.11/Q22
helpers and generic 64-bit rounding with inlined exact shifts/32-bit divide;
the Q5.11 power-of-two shift adds ~8%, the Q22 power-of-two shift is neutral
(within ~0.1%) because the 32-bit `divu` path is already fast, and packed
loads/hoist regressed cycles by ~10% and were dropped.

### GPU Native Nano P3 (D.4)

A second device-only patch (`patches/0002-gpu-native-nano-p3-fast-numeric.patch`)
applies the same exact Q5.11/Q22 fast numeric conversions to
`mini_native_scalar_expert` in `software/student_mini_native_nano.c`. On GPU
mapped-core RTL, all four measured length-7-prompt questions keep identical
golden tokens; whole-session geomean speedup is **1.3022×** (+30.2%) and the
`一加一？` session falls from 8,394,731 to 6,354,437 cycles (**1.3211×**).
First-token speedup on that question is **1.4254×**; per-token-after-first
speedup is **1.2249×**; host equivalence is 1,212/1,212 sessions bit-exact
(all 12 images plus random scale variants). See [`NANO.md`](NANO.md),
`results/native-metrics.json`, `results/native-provenance.json`.

### Post-route netlist replay (D.2)

The frozen physical netlist was recompiled with `tools/gatesim` (695,257 nets,
566,226 elements, 126,183 flops, 37 OpenRAM macros). A reconstructed release
boundary (icache-pipeline + timing cuts; original scalar RTL reproduces the
frozen baseline cycles exactly: 211,720 for ordinal 660, 393,003 for ordinal
670) was used to generate optimized port traces. Representative post-route
replays on the routed top + four block netlists all have **0 mismatched output
cycles and 0 races**:

| Operator | Ordinal | Checked cycles | Mismatches | Races |
|---|---:|---:|---:|---:|
| p3 | 660 | 98,915 | 0 | 0 |
| p1 | 0 | 107,514 | 0 | 0 |
| p2 | 330 | 115,555 | 0 | 0 |

This is representative (3 records), not the full 1000-record post-route
matrix; `results/gate-replay.json` and [`GATE-REPLAY.md`](GATE-REPLAY.md)
record the boundary hashes, program summary, trace hashes and that limitation.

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
  NANO.md
  GATE-REPLAY.md
  patches/0001-p3-gpu-fast-numeric.patch
  patches/0002-gpu-native-nano-p3-fast-numeric.patch
  results/host-equiv.txt
  results/native-host-equiv.txt
  results/metrics.json / metrics.csv / provenance.json
  results/native-metrics.json / native-provenance.json
  results/ablations.json
  results/gate-replay.json
  results/rtl-run-summary.txt
  tools/collect_p3_metrics.py / collect_ablation_metrics.py / collect_native_metrics.py
  tools/test_fast_equiv.c / fast_compat.h / run_fast_equiv.sh
  tools/reproduce_gpu_p3.sh
  tools/native_prepare_gpu.py / native_run_gpu_rtl.py / native_test_equiv.py
  tools/native_run_equiv.sh / native_run_matrix.sh / native_run_trunc.sh
```
