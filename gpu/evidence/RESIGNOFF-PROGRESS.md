# GPU 9000-die re-signoff — progress (2026-12-13)

## Physical macro-view fixes (all reproducible)

1. **Boundary-only met3 pin tabs** — removed the original internal met3 pin shapes that sat inside
   the macro obstruction (`promote_macro_pins_spread.py`).
2. **OBS fragmentation** — FastRoute only blocks the first/last gcell column/row of a wide
   obstruction, so OpenRAM's single giant met1/met2/met4 OBS rect let wires tunnel through; every
   OBS rect is now cut into <=1 um strips (physically identical) (`fragment_macro_obs.py`).
3. **Inward macro shift** — the partition pinned macros to the die edge; the blind memory-request
   bus was squeezed into ~8 um and routed through the macro. LL shifted +200 um in x; UL/UR
   shifted (+200,-200) um (`shift_block_macros.py`).

## Block status

| block | DRC | antenna | block setup/hold (budget) | notes |
|---|---|---|---|---|
| q1_LR | **0** | 2 (residual, documented) | −9.216 / +0.283 | accepted with `signoff_gate_override` |
| q0_LL | **0** | 1 (residual, documented) | −7.785 / +0.291 | macros shifted +200 um |
| q2_UL | 1 (residual: met2 via 32x256 macro) | 1 (residual, documented) | −20.128 / +0.307 | macros shifted (+200,-200); FPU-heavy |
| q3_UR | **0** | 5 (residual, documented) | −8.753 / +0.303 | macros shifted (+200,-200) |

Top assembled (`build/student-mini/gpu-top-v1`, 2366 chip pins); top-level route is running.

Antenna rounds use `STUDENT_MINI_ANTENNA_ITERS=6` (multi-iteration repair per process): LL went
669 -> 37 -> 1 in two rounds (LR needed eight rounds without it).

## Remaining

UL and UR full flows, then top assembly (`gpu_top_prepare.sh` with the four `accept.json`),
top-level route, full-chip STA (`run_student_mini_gpu_fullchip_sta.py`), and the block-context
useful-skew ECO if full-chip WNS < 0. Final report must keep block-budget WNS separate from the
full-chip sign-off number and must not claim DRC/antenna zero where the accept record overrides it.

## 2026-12-16 update

Top assembly and top GRT were completed after fixing OpenROAD null-layer guards, top chip-pin
placement (175 y-outside-die pins and half-outside-die x centers), top GRT incremental-repair
placement violations, and met4→met5 macro OBS propagation. Top detailed route still does not
converge: the rebuilt top has 19,285 nets / 25,116 block pins versus the frozen top's 9,217 nets /
15,860 signal pins, so GRT overflow crosses blocks on met1–met4 and DRT reports 705k–1.6M
violations at 10% of its first iteration. Full-chip post-route SPEF and 100 MHz closure remain
HOLD. Details in `top-route-attempts.md`, `top-route-attempts.json`, and `top-route-fixes/`.
