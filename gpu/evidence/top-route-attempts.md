# GPU 9000-die top-level route attempts (2026-12-16)

## Summary

The top-level OpenROAD crash was removed and global route now completes, but
top-level **detailed route does not converge**. The remaining blocker is
top-level channel congestion of the rebuilt partition netlist, not an OpenROAD
crash. Full-chip post-route SPEF and 100 MHz sign-off therefore remain
unavailable; the physical re-signoff status stays **HOLD**.

All attempts below used GPU-only processes; CPU work was not modified.

## Fixes applied during this pass

1. **OpenROAD null-layer guards** in `GlobalRouter::saveGuides` and
   `MakeWireParasitics` (already documented in `openroad-guide-crash-fix.md`):
   normal GRT and `estimate_parasitics` no longer abort on the top database.
2. **Top-level chip-pin placement fixes** in
   `sources/build/student-mini/gpu-top-v1/io.tcl`:
   - 175 extra chip pins were generated at y = 9001.16..9237.80 um, outside the
     9000 um die. They were relocated in order to the free left-edge slot range
     5763.00..5999.64 um (1.36 um pitch; no overlaps).
   - all left-edge pin centers were moved from x = 0.000 to x = 0.500 and
     right-edge pin centers from x = 9000.000 to x = 8999.500, so the
     `pin_size {1.0 0.3}` shapes lie inside the die. With x = 0 the DRT pin
     shape was -0.5..0.5 um and `DRT-0218` failed to connect the guide.
   - Reproduce with `top-route-fixes/relocate_extra_chip_pins.py` (applied to
     the original `io.tcl.bak`) followed by
     `top-route-fixes/shift_edge_pins_inside_die.py`. The generator
     `scripts/prepare_student_mini_gpu_top.py` still needs the same fix if the
     top is prepared again.
3. **Top PRE_GLOBAL_ROUTE hook** (`top-route-fixes/top_pre_grt_full_layers.tcl`,
   used by `gpu-top-v1/config.mk`):
   - signal/clock routing layers met1-5, clear NDRs, skip top
     `repair_timing_helper` and `check_placement`;
   - cap FastRoute congestion iterations (5 in the diagnostic run, 30 in the
     final attempt);
   - set `SKIP_INCREMENTAL_REPAIR=1`, `OPT_POST_GRT_WNS=1`,
     `SKIP_ANTENNA_REPAIR=1`: `repair_design_helper` inserted buffers that could
     not be legalized in the narrow strips (`DPL-0700`: 4837 placement
     violations) and GRT antenna repair inserted thousands of top diodes. The
     top GRT now keeps the CTS placement/netlist unchanged.
4. **OpenROAD met5-over-block guard** (`student_mini_top_met5_guard` in
   `GlobalRouter.cpp::layerIsBlocked`): the original code copied the full-block
   met4 macro OBS onto met5, although `prepare_student_mini_gpu_top.py` removes
   the block met5 OBS from the abstracts to allow top-level met5 routing over
   the blocks. The patch only copies an actual max-layer OBS and leaves met5
   free over the blocks. Rebuilt and installed `/home/ywt/.local/bin/openroad`
   (`sha256 229104a2…a740`); see `top-route-fixes/patch_openroad_met5.py`.

Final file SHAs (`top-route-attempts.json`):
- `top_pre_grt_full_layers.tcl`: `4ca390ee…37e8`
- `gpu-top-v1/config.mk`: `614c0ff6…e3b6`
- `gpu-top-v1/io.tcl`: `dad9cc41…9195`
- `GlobalRouter.cpp`: `0978149f…dc30`
- `/home/ywt/tools/openroad-install/bin/openroad`: `229104a2…a740`

## Attempt log (all on the 9000 die, 4 hardened quadrants)

| Work / variant | Top changes | GRT | DRT result |
|---|---|---|---|
| `8293a1af…` / `…final-8293a1af5e76ce30` | null guards + top hook (5 iters) | finished | failed immediately: `DRT-1231 Pin PIN/mem_rsp_data_i[164] does not have access point` (y > die) |
| `812c3c1c…` / `…final-812c3c1c64063ec9` | y-relocated pins (still x=0) | finished | failed: `DRT-0218 Guide is not connected to design for net mem_rsp_data_i[209]` (pin bbox half outside die) |
| `dddb6c68…` / `…final-dddb6c68d87857cb` | x/y pins inside die, incremental repair still enabled (5 iters) | finished | 12.48M violations after 0th iteration; 6 h timeout (repair_design left 4837 placement violations) |
| `c0a31e76…` / `…final-c0a31e7610e2dc57` | skip incremental repair/GRT antenna, 5 iters | 82 s, congestion warning | 705,088 violations at 10% of 0th iteration (10m20s), stopped |
| `74c69142…` / `…final-74c69142e327a9a4` | met5 guard + 30 iters + skip incremental | 4823 s, congestion warning | 1,603,064 violations at 10% of 0th iteration (15m42s), stopped |

Machine-readable details and log paths are in `top-route-attempts.json`.

## Why the rebuilt top still cannot detailed-route

- Frozen release top: die 7400, 9,217 nets, 15,860 connected block signal pins,
  GRT 34 s, DRT 161 s, DRC 0 / antenna 0.
- Rebuilt top (9000): 19,285 nets, 25,116 block pins, 29,681 instances
  (24,427 tap cells + 5,231 signal cells); the rebuilt partition has roughly
  2x the top net/pin count and must fit in the same 100 um quadrant channels.
- Even after allowing met5 over blocks, the final attempt's `route.guide` had
  5,964 nets with deep met1-met4 guide rectangles inside blocks (63,903 rects:
  met4 40,712, met3 11,409, met2 6,751, met1 5,031). FastRoute only uses
  blocked/capacity-0 block-interior edges under `-allow_congestion`, i.e. the
  channel capacity is exhausted and the overflow is routed through the blocks.
  DRT then sees the block abstracts' met1-met4 OBS and produces millions of
  violations. Met5 is horizontal only, so it cannot carry the required long
  vertical traversals through the 100 um vertical channel.
- Consequently, closing the top requires addressing the partition/top
  congestion (fewer top nets/pins, wider channels or a different floorplan /
  top-level buffering strategy), not another router bug workaround.

## Current sign-off status

- Blocks: DRC `0/0/1/0` (UL has 1 residual met2 macro short), antenna nets
  `1/2/1/5` (9 total), block-budget setup WNS `−7.785 / −9.216 / −20.128 /
  −8.753 ns`, hold positive.
- Top: GRT produces guides, detailed route fails to converge; no top
  `6_final.v/spef/sdc`.
- Full-chip STA (`fullchip-sta/fullchip.rpt`) remains the earlier fallback with
  real block SPEFs and ideal top wires: setup WNS −19.099 ns, hold +0.254 ns.
  Real top parasitics would be worse.
- **100 MHz re-signoff is still HOLD.** No value is claimed as zero where it
  is not.
