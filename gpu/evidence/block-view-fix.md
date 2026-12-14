# Block DRC root cause and fix (2026-12-12)

## Symptom

LR (and LL) detailed route converged to a small residual DRC set that never reached zero:

- LR: 5 violations, all `Short`, all `inst:<macro> net:<...>` on **met2**
- bbox of every one is a single met2 wire width (`0.14 um`) wide and exactly the macro's
  met2 obstruction height (`y 444.86..811.86` = `0.62..367.62` offset by the instance origin)

## Root cause

The rebuilt OpenRAM 1.2.50 LEF gives every signal pin:

1. the original internal pin shape on **met3, inside the macro's met1..met4 obstruction**
   (e.g. `din0[0]` rect `142.965 7.335 143.455 7.825`), and
2. two met3 boundary tabs added by `promote_macro_pins_spread.py` in the `0..0.38` and
   `h-0.38..h` strips (outside the obstruction).

Detailed route prefers the internal shape (shorter).  To escape it must cross the macro's own
met2/met3 obstruction, which it cannot do legally, so the escaping met2 wire lands on the
obstruction: a `Short` whose bbox is exactly wire width x obstruction height.  Confirmed from the
routed DEF: `net65541` is `u_macro din0[51] -> wire65823 X`, i.e. a route into a macro input pin.

## Fix

`promote_macro_pins_spread.py` now **drops the original PORT shapes** and keeps only the two
boundary tabs (`0..0.38`, `h-0.38..h`, met3).  The router can then only enter the macro on the
legal boundary strips.  Pin count and connectivity are unchanged (the tabs belong to the same
mterm); timing libraries are untouched.

- Regenerated LEFs: 6 macros, e.g. `vortex_sp_64x128_w8` signal pins 154, met3 shapes 309 (2 tabs
  each + 1 OBS rect).
- The flow re-reads `ADDITIONAL_LEFS` on a fresh block run (a rewritten `config.mk` invalidates
  the earlier stages), so a block re-flow picks the fix up without ODB surgery.

## Residual antenna

The last antenna net (`part__182531_`, a block input port feeding `input1942/A`,
`sky130_fd_sc_hd__clkdlybuf4s50_1`) is a **gate side-area** violation: partial 8647.40 vs
required 8511.92 on met3 (+1.6%).  Diodes cannot be inserted on a BTerm-driven net and `split`
only follows instance outputs, so neither mode touches it.  The `antenna_round.tcl` **`upsize`**
mode is the right fix: it swaps the gate for the next drive strength (`clkdlybuf4s50_2`), whose
larger input gate area brings the ratio to ~0.5.  `gpu_antenna_rounds.py` now accepts an explicit
first mode (`upsize`).

## Validation

LR is being re-flowed from floorplan with the corrected LEFs; the acceptance criterion is
`detailedroute__route__drc_errors == 0`, then antenna rounds (default + `upsize`) to
`check_antennas == 0`, then `gpu_block_finish.py` (fill/finish/abstract) and
`gpu_accept_block.py`.
