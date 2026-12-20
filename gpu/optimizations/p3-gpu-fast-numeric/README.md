# GPU P3 fast-numeric optimization

This directory records a GPU-only P3 optimization for the mapped Vortex RTL
replay of the 1000-record `student_mini` workload. It changes the device P3
kernel path in `software/student_mini_scalar.c`; it does not change the CPU
path, test inputs, golden vectors, clock, or the GPU hardware RTL/netlist.
For the consolidated scoring report (test conditions, hand-calc vs STA/SPEF/power,
figures, provenance/raw-log index), see `gpu/evidence/GPU-FINAL-REPORT.md`.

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

Host/CPU code and P1/P2 source branches stay on the original scalar source.
The rebuilt kernel's code layout shifts slightly, which accounts for the small
(~0.6%) P1/P2 cycle/instruction differences seen below; there is no P1/P2
algorithmic change.

## Results

### Measured GPU RTL replay (all 1000 records, final work `ed777…` on the reconstructed release boundary)

Baseline cycles/instructions are the frozen release records in
`gpu/assets/data/records/gpu.jsonl`. With the original scalar source on the
reconstructed release boundary (icache latency 3 + timing cuts;
`project-banked.v` SHA-256 `bf9002…fa03`), the baseline RTL replay reproduces
those frozen values exactly on sampled ordinals 0, 330, 660 and 670
(104,582 / 112,569 / 211,720 / 393,003 cycles; P3 instruction counts
18,856 / 35,822 match too). The optimized kernel was fully replayed on the
same boundary (`ed777c33…`, final scalar SHA-256 `9c63f93d…bce9`, patch
SHA-256 `b6d538d5…b096`).

| Operator | Records | Geomean speedup | Min / max speedup | Mean cycles baseline → optimized | Mean instructions baseline → optimized |
|---|---:|---:|---:|---:|---:|
| p1 | 330 (class 0) | **1.00680×** (+0.68%) | 1.00212× / 1.01726× | 111,886 → 111,374 | 9,542.3 → 9,539.8 |
| p2 | 340 (class 0) | **1.00628×** (+0.63%) | 1.00160× / 1.01703× | 129,367 → 128,868 | 11,211.7 → 11,206.8 |
| p3 | 330 (classes 0/4/7) | **1.97605×** (+97.60%) | 1.01559× / 2.68479× | 298,378 → 125,772 | 27,002.8 → 10,892.7 |
| **all 1000** | **1,000** | **1.25750×** (+25.75%) | 1.00160× / 2.68479× | 179,372 → 122,073 | 15,871.9 → 10,553.1 |

- **P3 valid records (250 = 25 cases × 10 seeds):** geomean **2.4440×**
  (min 2.2028×, max 2.6848×); mean cycles 385,029 → 157,336; mean
  instructions 35,075.3 → 13,810.4 (**2.5375×** geomean instruction-speedup).
- **P3 error records (80: 20 BAD_DESCRIPTOR, 50 NUMERIC_ERROR, 10 BUS_ERROR):**
  geomean 1.01702×; unchanged validation/status outputs, cycles dominated by
  fixed kernel startup (27,595 → 27,134).
- **Correctness:** `records_measured=1000`, `mismatches=[]`,
  `class_drift=[]`; every optimized output is bit-identical to baseline/golden,
  and P3 counter classes 0/4/7 agree on output, instructions and cycles.
  Required runs: P3 990/990 (classes 0/4/7) and P1/P2 670/670 (class 0),
  all complete; transient startup crashes were retried by the official runner
  and one hung P3 class-7 run (ordinal 837) was killed and rerun to completion,
  with no final failures.
- **Memory traffic (P3, all 330 records via classes 4/7):** D-cache accepted
  8-byte requests 1,145,696 → 893,448 (**−22.02%**, cache bytes 9.17M → 7.15M);
  external accepted 64-byte blocks (DMA bytes) 8,610,624 → 8,165,184
  (**−5.17%**). P2 had class 4/7 traffic records for only 110/340 ordinals:
  D-cache 123,090 → 123,000 and DMA 2,021,632 → 1,942,272 on that subset;
  P1 traffic was not measured (`没有测`). P1/P2 cycle/instruction counts above
  are from class 0.
- **Costs:** no problem slowed down; the worst ratio is 1.00160× (P2), i.e.
  every one of the 1,000 records is at least 0.160% faster. Hardware RTL/
  netlist and clock are unchanged (software device-kernel change only); logic
  area is unchanged. **Power and energy were not re-measured (`没有测`)**; the
  frozen physical power report still describes the same hardware netlist but
  the optimized kernel's dynamic power/energy is not measured here. Physical
  signoff was not re-run for this software-only change. Representative
  post-route replays and the final-boundary gate matrix status are in
  `GATE-REPLAY.md` and `results/gate-matrix*.json`.

### Ablation (sampled P3 records, class 0, earlier `ae31…` boundary)

All ablation variants below were built and run on the same earlier `ae31…`
mapped boundary so relative effects are directly comparable; main final
numbers above use the reconstructed release boundary.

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
mapped-core RTL, all 12 measured questions keep identical golden tokens;
whole-session geomean speedup is **1.3046×** (+30.5%) and the `一加一？` session
falls from 8,394,731 to 6,354,437 cycles (**1.3211×**).
First-token speedup on that question is **1.4254×**; per-token-after-first
speedup is **1.2249×**; host equivalence is 1,212/1,212 sessions bit-exact
(all 12 images plus random scale variants). Post-route gate-level token
reproduction passes for one frozen Nano question (`嗨`: 4,511,913 checked
cycles, 0 mismatches, 0 races, tokens `[23, 52, 109, 4]`); see
[`NANO.md`](NANO.md), `results/native-metrics.json`,
`results/nano-gate-replay.json` and `results/native-provenance.json`.

### Post-route netlist replay (D.2)

The frozen physical netlist was compiled with `gatesim_eq4` (695,257 nets,
566,226 elements, 126,183 flops, 37 OpenRAM macros) from the port-order-
corrected replay top (`mem_rsp_error_i` declared `[0:1]` like the RTL; see
`GATE-REPLAY.md` and `gpu/evidence/raw/gate-replay/port-fix/`). All 1000
operator records for both the optimized final source and the original source
were traced on the final reconstructed boundary (`project-banked.v` SHA-256
`77865a9f…c938964d`) and replayed on the routed top + four block netlists:
checking **301,736,145**
output cycles with **0** mismatched cycles and
**0** races; gate-cycle geomean speedup
**1.30768×**. Details, per-operator results and raw
evidence are in [`GATE-REPLAY.md`](GATE-REPLAY.md),
`results/gate-matrix.json` and `gpu/evidence/raw/gate-matrix/`.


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
  tools/collect_p3_metrics.py / collect_ablation_metrics.py / collect_gate_replay.py
  tools/test_fast_equiv.c / fast_compat.h / run_fast_equiv.sh
  tools/reproduce_gpu_p3.sh
  tools/gate_replay_setup.py / gate_replay_compile.sh / gate_replay_run.py / gate_replay_representative.sh
  tools/native_prepare_gpu.py / native_run_gpu_rtl.py / native_test_equiv.py / native_collect_metrics.py
  tools/native_run_equiv.sh / native_run_matrix.sh / native_run_trunc.sh
```
