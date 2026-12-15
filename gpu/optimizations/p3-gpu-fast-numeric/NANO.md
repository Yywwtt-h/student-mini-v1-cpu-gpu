# GPU Native Nano P3 fast-numeric path (D.4)

## Change

`patches/0002-gpu-native-nano-p3-fast-numeric.patch` modifies only
`software/student_mini_native_nano.c` under `#if defined(__HIP_DEVICE_COMPILE__) ||
defined(__CUDA_ARCH__)`. The Native Nano GPU kernel executes
`mini_native_scalar_expert` (P3) twice per active row per token; the device
projection maps its `course_*` calls to the generic noinline/optnone GPU
helpers. The patch adds the same exact fast conversions used by the P3
operator path:

- `nano_scale_to_q5_11`: exact Q5.11 conversion using power-of-two shift+RNE
  (`sig == 0x800000`) or an explicit 64-bit product/shift+RNE for other valid
  scales; same scale validation and return codes as the baseline;
- `nano_q22_requantize_int8`: exact Q22→INT8 with saturation threshold
  `128*significand`, exact `>>23`+RNE for `sig == 0x800000`, and one RV32M
  32-bit `divu` for other valid scales; same overflow/validation behavior;
- SiLU, BF16, attention, norm, matmul, dot loops, and the entire CPU/host path
  are unchanged.

## Host equivalence

`tools/native_run_equiv.sh` compares baseline and fast `mini_native_generate`
on all 12 frozen selected images, each with the deployed scales plus 100 random
valid scale sets (12 × 101 = **1,212 full session comparisons**), checking the
entire `mini_native_result` byte-for-byte:

```text
{"tests": 1212, "failures": 0, "status": "PASS"}
```

Evidence: `results/native-host-equiv.txt`.

## GPU mapped-core RTL measurements

Tool: `tools/native_run_gpu_rtl.py` builds the projected `native_nano.cu` on
the mapped-core Vortex RTL boundary and runs one whole-session kernel launch.
Both baseline and optimized used the same boundary (`ae31…`), input images,
clock (100 MHz) and counter source (RTL PERF). Four MINT questions with the
same prompt length (7 tokens) reuse the same compiled kernel and were run on
RTL; tokens and outputs match the golden transcript:

| Question | Token count | Baseline cycles | Optimized cycles | Speedup | Baseline instr | Optimized instr |
|---|---:|---:|---:|---:|---:|---:|
| 一加一？ | 5 | 8,394,731 | 6,354,437 | **1.3211× (+24.3%)** | 842,200 | 633,260 |
| 你叫什么 | 7 | 10,567,226 | 8,153,644 | 1.2960× | 1,059,540 | 812,418 |
| 介绍自己 | 7 | 10,563,698 | 8,151,893 | 1.2959× | 1,059,161 | 812,213 |
| 你是谁呀 | 7 | 10,559,509 | 8,147,883 | 1.2960× | 1,058,758 | 811,826 |

Geomean session speedup across the four measured questions: **1.3022×**
(+30.2%). All four token sequences match the frozen golden tokens and baseline
outputs.

### Three reported times (question 一加一？, 5 tokens, hardware RTL cycles)

First-token time was measured with a truncated measurement-only kernel
(`step < 1` in `mini_native_generate`; `tools/native_run_trunc.sh`); the full
session has 5 tokens (the 5th is EOS). Per-token-after-first is derived from
the measured full-session minus measured first-token cycles:

| Metric | Baseline | Optimized | Speedup |
|---|---:|---:|---:|
| First token (prefill + token 0) | 4,344,767 cycles | 3,048,018 cycles | **1.4254×** |
| Per token after first (avg of tokens 1–4) | 1,012,491.0 cycles | 826,604.8 cycles | **1.2249×** |
| Whole session (5 tokens) | 8,394,731 cycles | 6,354,437 cycles | **1.3211×** (+24.3%) |
| Whole-session average per token | 1,678,946.2 cycles | 1,270,887.4 cycles | 1.3211× |
| Instructions whole session | 842,200 | 633,260 | 1.3299× |

The main D.4 metric (whole-session time) is **24.3% faster** on this question
and **30.2% faster** (geomean) across the four measured questions, well above
the 2% threshold. At 100 MHz the optimized question session is 63.54 ms
(8.39M cycles = 83.95 ms baseline); this wall-clock conversion is derived from
RTL cycles, not host timing.

## Scope and limitations

- Eight other frozen questions (different prompt lengths) were verified by the
  host equivalence test against baseline; they were not rebuilt/run on GPU RTL
  in this pass because prompt length is a compile-time constant in the
  generated kernel.
- No hardware RTL/netlist change: the optimized kernel runs on the same mapped
  Vortex hardware. Gate-level replay of the Native Nano kernel was not run.
- `results/native-metrics.json` has the per-question records, the first-token
  decomposition and the summary; `results/native-provenance.json` records build,
  binary, record and patch SHA-256 values.
- `tools/native_prepare_gpu.py` is a local copy of the native projection script
  that avoids importing the missing `deepseek_v32` module from the frozen
  preflight tool.
