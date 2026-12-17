# Interactive CPU RTL ablations — 2026-12-17

Purpose: switch off one part of the P3 fast-numeric cut at a time and measure
the actual VexRiscv RTL interactive chat cycles with the same frozen
`sqrt5-image`, question `根号5=？`, and 100 MHz clock.  Each variant was built
with `interactive/tools/build_chat_sim.py` and driven with
`interactive/tools/chat_driver.py`; source changes are in
`patches/0002-p3-cpu-fast-numeric-nano-c.patch` / `software/student_mini_native_nano.c`.

Predictions were written before running the ablations in
`../ablation-predictions-2026-12-17.md`.

| Variant | Disabled factor(s) | Predicted cycles | Measured cycles | Measured vs optimized | Instructions | I-bus bytes | D-bus bytes | Tokens / status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| baseline | all fast-numeric changes + inlining (original C) | ~11,825,000 | **12,061,254** | +2,398,053 (+24.8%) | 6,810,187 | 4,061,984 | 1,765,260 | 11 exact / 0 |
| no_q5_fast | Q5.11 predecode + shift/RNE; Q10.22 fast path + inlining kept | ~10,210,000 | **12,245,980** | +2,582,779 (+26.7%) | 6,604,765 | 4,905,024 | 1,626,508 | 11 exact / 0 |
| no_q22_fast | Q10.22 predecode + presaturate/32-bit div; Q5.11 fast path + inlining kept | ~9,940,000 | **10,932,018** | +1,268,817 (+13.1%) | 6,596,851 | 2,638,848 | 1,776,908 | 11 exact / 0 |
| no_inline | inline SiLU LUT + BF16-RNE; fast Q5.11/Q10.22 kept | ~9,685,000 | **9,961,161** | +297,960 (+3.1%) | 6,469,150 | 1,556,544 | 1,622,540 | 11 exact / 0 |
| optimized | none | ~9,663,000 | **9,663,201** | 0 | 6,472,184 | 1,015,872 | 1,693,676 | 11 exact / 0 |

Raw data: `interactive_ablations.json`, `*_chat.log`, `run_all.log`.
The existing optimized interactive log is
`../../interactive/results/chat-sqrt5.txt`.

## Why the predictions differed

- `no_q5_fast` came out slightly **slower** than baseline (12,245,980 vs
  12,061,254 cycles) even though it executed fewer instructions (6.604M vs
  6.810M): I-bus bytes rose to 4.905M (vs 4.062M baseline and 1.016M
  optimized).  Replacing the Q5.11 path while keeping the other fast code
  changed code layout and I-cache footprint; the extra cache-fill traffic
  outweighed the saved instructions.  This is direct evidence that on this
  16 KiB I-cache RV32IM target, a local numeric simplification must be judged
  on whole-session I-bus bytes/cache behaviour, not just instruction count.
- `no_q22_fast` also pays an I-cache penalty (2.639M I-bus bytes), so its
  measured delta (+1.269M cycles) is larger than the ~+275k cycle estimate
  based on division count alone.
- `no_inline` has only +298k cycles over optimized (I-bus 1.557M vs 1.016M),
  smaller than the two main arithmetic cuts but still measurable.
- The baseline interactive build is 12.061M cycles, slightly above the
  one-shot baseline log (11.861M cycles); both use the same CPU RTL, but the
  interactive session includes prompt tokenization/streaming code and a
  different code layout.  One-shot baseline/optimized logs remain the source
  for per-token cumulative-cycle breakdown (`nanochat-timing-table.json`).
