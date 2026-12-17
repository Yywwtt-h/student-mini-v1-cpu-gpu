# P3 fast-numeric ablation predictions (written before running the ablations)

Date: 2026-12-17
Baseline input: same VexRiscv Full_4k RTL, same frozen `sqrt5-image` image,
same question `根号5=？`, same 100 MHz clock; only
`software/student_mini_native_nano.c` is changed per variant.

Known reference from the earlier one-shot RTL runs:

- baseline one-shot Q&A: 11,860,794 cycles, P3 1,792,035 cycles;
- optimized one-shot Q&A: 9,698,379 cycles, P3 972,892 cycles;
- optimized interactive Q&A: 9,663,201 cycles.

Prediction for the interactive full Q&A cycle count if the optimization is
switched off one factor at a time (the predicted saving from each factor is
based on its share of the 819,143 P3-cycle reduction; Q5.11 conversions occur
twice per P3 element and Q10.22 once, so the initial estimate splits the P3
saving roughly 2/3 Q5.11 and 1/3 Q10.22; inlining is expected to be small):

| Variant | What is disabled from the optimized code | Predicted interactive Q&A cycles | Predicted delta vs optimized |
|---|---|---:|---:|
| baseline | all fast-numeric changes and inlining (original C) | ~11,825,000 | ~+2,160,000 |
| no_q5_fast | scale predecode + shift/RNE Q5.11 (uses baseline Q5.11 helper); Q10.22 fast path and inlining kept | ~10,210,000 | ~+550,000 |
| no_q22_fast | scale predecode + pre-saturation/32-bit Q10.22 path (uses baseline Q10.22 helper); Q5.11 fast path and inlining kept | ~9,940,000 | ~+275,000 |
| no_inline | inline SiLU LUT lookup and BF16-RNE (uses baseline operator helpers); fast Q5.11/Q10.22 kept | ~9,685,000 | ~+20,000 |
| optimized | none (current optimized source) | ~9,663,000 | 0 |

All variants must still produce the same 11 generated tokens
`[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]` and status 0.
