# GPU Native Nano P3 fast-numeric path (D.4 / A3)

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

## GPU mapped-core RTL measurements — all 12 frozen questions

Tool: `tools/native_run_gpu_rtl.py` builds the projected `native_nano.cu` on
the mapped-core Vortex RTL boundary (`ae31…` boundary, 100 MHz, PERF=1) and
runs one whole-session kernel launch per question. Prompt token count is a
compile-time constant, so baseline and optimized kernels were built per
distinct prompt length (4, 6, 7, 9, 10, 11 tokens; length-7 work reused from the
earlier four-question run; the other five lengths built via
`tools/native_prepare_gpu.py` + `native_run_gpu_rtl.py build`; work paths in
`results/native-provenance.json` `full12`). Every run below completed with
exit code 0, matched its image host-golden token sequence and matched between
baseline and optimized (26/26 runs including the open-question probe):

| # | Question | Prompt tokens | Output tokens | Baseline cycles | Optimized cycles | Speedup | Tokens match golden |
|---:|---|---:|---:|---:|---:|---:|---|
| 0 | 你好呀 | 6 | 4 | 6,695,349 | 5,022,342 | 1.33311× | yes (base+opt) |
| 1 | 早上好 | 6 | 4 | 6,683,504 | 5,008,115 | 1.33453× | yes (base+opt) |
| 2 | 嗨 | 4 | 4 | 5,376,194 | 4,074,626 | 1.31943× | yes (base+opt) |
| 3 | 你叫什么 | 7 | 7 | 10,567,226 | 8,153,644 | 1.29601× | yes (base+opt) |
| 4 | 你是谁呀 | 7 | 7 | 10,559,509 | 8,147,883 | 1.29598× | yes (base+opt) |
| 5 | 介绍自己 | 7 | 7 | 10,563,698 | 8,151,893 | 1.29586× | yes (base+opt) |
| 6 | 今天天气怎么样？ | 11 | 11 | 18,498,989 | 14,590,215 | 1.26790× | yes (base+opt) |
| 7 | 今天会下雨吗？ | 10 | 11 | 17,623,368 | 13,896,404 | 1.26820× | yes (base+opt) |
| 8 | 现在冷不冷？ | 9 | 11 | 16,806,831 | 13,274,299 | 1.26612× | yes (base+opt) |
| 9 | 一加一等于几？ | 10 | 5 | 10,481,000 | 7,879,712 | 1.33012× | yes (base+opt) |
| 10 | 1+1是多少？ | 10 | 5 | 10,501,400 | 7,897,763 | 1.32967× | yes (base+opt) |
| 11 | 一加一？ | 7 | 5 | 8,394,731 | 6,354,437 | 1.32108× | yes (base+opt) |

Geomean whole-session speedup across **all 12 frozen questions**:
**1.30458×** (min 1.26612×, max 1.33453×), well above the 2% D.4 threshold.
Every question's output token sequence matches golden for both baseline and
optimized (`results/native-metrics.json` `summary`:
`questions_measured=12`, `all_tokens_match=true`,
`baseline_and_optimized_all_match_golden=true`). The 24 frozen-question runs +
2 open-question runs all completed; raw transcripts are copied under
`gpu/evidence/raw/nano/full12/` with hashes in `gpu/evidence/raw/SHA256SUMS`.

### Three reported times (question 一加一？, 5 tokens, hardware RTL cycles)

First-token time was measured with a truncated measurement-only kernel
(`step < 1` in `mini_native_generate`; `tools/native_run_trunc.sh`); the full
session has 5 tokens (the 5th is EOS). Per-token-after-first is derived from the
measured full-session minus measured first-token cycles:

| Metric | Baseline | Optimized | Speedup |
|---|---:|---:|---:|
| First token (prefill + token 0) | 4,344,767 cycles | 3,048,018 cycles | **1.4254×** |
| Per token after first (avg of tokens 1–4) | 1,012,491.0 cycles | 826,604.8 cycles | **1.2249×** |
| Whole session (5 tokens) | 8,394,731 cycles | 6,354,437 cycles | **1.3211×** (+24.3%) |
| Whole-session average per token | 1,678,946.2 cycles | 1,270,887.4 cycles | 1.3211× |
| Instructions whole session | 842,200 | 633,260 | 1.3299× |

At 100 MHz the optimized `一加一？` session is 63.54 ms (baseline 83.95 ms);
this conversion is derived from RTL cycles, not host timing.

## Open question probe (A3.2 / A3.3 / A3.4)

A new input-only image for `根号5等于几？` was generated with the deployed
`ptq.npz` runtime (`tools/export_native_open_image.py`; the same runtime
reproduces the frozen 12/12 golden tokens). Its prompt length is 10 tokens, so
the already-built length-10 baseline/optimized kernels were reused;
`base-open` and `opt-open` both finished and produced tokens identical to each
other and to the host-reference golden:

- Prompt tokens: `[1, 2, 5, 5, 5, 92, 16, 27, 111, 3]` (length 10; image SHA-256
  `9d30e181ec709efb7c80b17716368bedf724d2d532f1e9e972c1d740c03dc2d7`; image
  manifest and host-golden copied to `gpu/evidence/raw/nano/full12/`)
- Output tokens: `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`
- Answer text: **“我无法获知实时天气。”** (verbatim; baseline and optimized
  identical)
- Cycles: baseline 17,670,867 → optimized 13,945,062 (**1.26718×**)
- Interpretation (honest): the 11,344-parameter character model was trained
  only on four small template domains (greeting/identity/weather/arithmetic)
  where every weather question shares the fallback answer “我无法获知实时天气。”;
  asked an out-of-domain arithmetic question `根号5等于几？`, it emits that
  weather fallback phrase. This is **not** a correct calculation of √5; it is
  an off-topic memorized fallback, not a fabricated real-time fact (A3.3). It
  demonstrates why A3.4's explanation (tiny parameter count/template-trained
  vocabulary, no general arithmetic/world knowledge) is the right account.
  The GPU RTL run record is real (26/26 runs completed, including the open
  question), but NanoChat has no correct `根号5` answer.

Additional open-question GPU RTL probes (same method, reusing already-built
prompt-length kernels; baseline/optimized token sequences identical and match
the host-reference golden):

| Question | Prompt tokens | Baseline cycles | Optimized cycles | Speedup | Output text | Assessment |
|---|---:|---:|---:|---:|---|---|
| 你好吗？ | 7 | 7,380,024 | 5,519,846 | 1.33700× | 你好！ | reasonable greeting for a greeting-like out-of-set wording |
| 你是谁 | 6 | 9,795,404 | 7,566,365 | 1.29459× | 我是小助手。 | reasonable identity answer |
| 3+4是多少？ | 10 | 17,681,961 | 13,955,854 | 1.26699× | 我无法获知实时天气。 | off-topic weather fallback for arithmetic; not a correct sum |

These show the model can answer some simple out-of-set phrasings reasonably
when they resemble a trained domain, but fails off-domain arithmetic such as
`根号5等于几？`/`3+4是多少？`.

## Post-route gate-level replay (A3.5)

The Native Nano post-route gate-level replay now passes for the frozen question
`嗨` (the RTL trace question with the gate-compatible selected image
`daff2462…`):

- **Final RTL boundary:** reconstructed by
  `tools/reconstruct_final_boundary.py` from the pinned vendor source with the
  FPU sign-cut/initial-difference 57-cycle configuration, signed33 multiplier
  cut, SRAM idle-read hold, icache latency 3, FMA split/perf delta and fault
  adapters (`project-banked.v` SHA-256
  `77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d`). The
  frozen routed netlist contains the same feature patches; the earlier
  `boundary-icache-timing` copy (`bf9002…fa03`) lacked the FPU/multiplier/hold
  patches and its trace failed replay at cycle 123139 (failure record retained
  under `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/`).
- **RTL trace:** work `897e48be…`, `port-trace.txt` SHA-256
  `901cf56ab640106a2df0851c0be104a4c189b5b791acbbf7bbb35e5dbd6962c6`,
  ends `E 4511921`; transcript cycles 4,508,080 / instructions 406,919;
  tokens `[23, 52, 109, 4]`, identical to golden and the native RTL reference.
- **Gate replay:** routed top + four block netlists with `gatesim_eq4`
  (OpenRAM same-edge port-0 write / port-1 read ordered read-before-write to
  match Verilator, see the macro-order evidence) and the complete trace:
  checked cycles **4,511,913**, mismatched cycles **0**, races **0**, macro
  R/W conflicts 9,076; gate tokens `[23, 52, 109, 4]` equal RTL/golden.
  A 130,000-cycle truncation had already checked 129,992 cycles with 0
  mismatch / 0 races across the old 123139 failure point.
- **Evidence:** `results/nano-gate-replay.json`, `NANO.md`,
  `gpu/evidence/raw/nano/gate-opt-daf/` (RTL trace, raw transcript, gatesim
  logs/command, boundary receipt); the operator-matrix port-order fix is
  recorded separately in `gpu/evidence/raw/gate-replay/port-fix/`. That fix
  corrects `mem_rsp_error_i` declaration order `[1:0]` → `[0:1]` in the replay
  top; the complete Nano trace above was run with the pre-fix program and
  drives `mem_rsp_error_i = 0` at every cycle, so the two orders are
  behaviourally identical for this trace (recorded in the result JSON).
- **Scope:** this proves post-route netlist token reproduction for this one
  frozen Nano question; the other 11 Nano questions were measured on RTL, not
  individually gate-replayed.

## Scope and limitations

- All 12 frozen questions are now measured on GPU mapped-core RTL for both
  baseline and optimized kernels (26 RTL runs including the open question);
  post-route gate-level token reproduction was run for one frozen Nano question
  (`嗨`, zero mismatches over the complete 4.4M-cycle trace) and is recorded
  above; the other 11 Nano questions were not individually gate-replayed.
- No hardware RTL/netlist change: the optimized kernel runs on the same mapped
  Vortex hardware; no new physical signoff.
- `results/native-metrics.json` has the per-question records (with seed=0,
  input image SHA-256, prompt tokens, golden tokens, baseline/optimized
  cycles/instructions, tokens_match), the open-question record,
  `extra_open_probes` (你好吗？/你是谁/3+4是多少？), the first-token
  decomposition and the 12-question summary; raw transcripts and
  the open-question image/manifest/host-golden are copied to
  `gpu/evidence/raw/nano/full12/` with hashes in
  `gpu/evidence/raw/SHA256SUMS`;
  `results/native-provenance.json` has the full12 works/runs hashes.
- `tools/native_prepare_gpu.py` is a local copy of the native projection
  script; `tools/export_native_open_image.py` injects the missing
  `deepseek_v32.Status` stub and uses the deployed `ptq.npz` runtime (ml_dtypes
  installed into `/home/ywt/gpu-resignoff/pylibs` for host-golden generation
  only).
