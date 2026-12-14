# Edge-macro bus channel and the macro shift fix

## Symptom

With the fragmented OBS (see `obs-fragmentation-fix.md`) LR routed DRC-clean, but LL still had
**110 met1/met2 shorts on one macro** (`g_banks[0].g_data_slice[5]`), 13 nets.  The global-route
guide itself carried full-height met2/met1 segments through that macro.

## Root cause

The partition places the dcache macros at the **block die edge** (`x=20`, only ~10 um inside the
core at `x=10.12`).  The blind `mem_req_data_o`/`mem_req_byteen_o` bus from the left die-edge chip
pins is squeezed into that ~8 um channel; global route overflows through the macro even with the
OBS blocked (the obstruction reduces capacity but congestion can still use the residual), and DRT
leaves the shorts.

LR did not hit it because its macro row assignment put the busy bus away from the edge macro.

## Fix

Shift every macro of the block inward to open a real channel:

- LL: `+200 um` in x (`shift_ll_macros.py`).  Left channel becomes ~210 um.
- UL/UR: `+200 um` in x and `-200 um` in y (macros were at both the left and top die edges), via
  `shift_block_macros.py <key> 200 -200`.

The macros are internal to the hard block, so the top level and the block pins are unchanged; a
new floorplan/place/CTS/route re-reads the shifted `macro-placement.tcl`.

## Effect (LL)

- guide segments through the macro: 18 -> 9 (only grazing the new left edge, inside the channel)
- GRT antenna violations: 624 -> 19
- **detailed route DRC: 0**
- finish/PSM pass (VDD IR 0.13 %, VSS 0.11 %), abstract generated
- post-DRT antenna: 669 nets, handled by the post-DRT antenna rounds

Files: `gpu/tools/shift_ll_macros.py`, `gpu/tools/shift_block_macros.py`.
