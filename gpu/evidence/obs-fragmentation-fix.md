# OpenRAM macro OBS: FastRoute interior-blocking bug and the fragmentation fix

## Root cause (confirmed in OpenROAD source)

`FastRouteCore::addVerticalAdjustments` (`src/grt/src/fastroute/src/FastRoute.cpp`):

```cpp
for (int x = first_tile.getX(); x <= last_tile.getX(); x++)
  for (int y = first_tile.getY(); y < last_tile.getY(); y++)
    if (x == first_tile.getX())      /* block first column */
    else if (x == last_tile.getX())  /* block last column  */
    else                             /* INTERIOR: reduce = 0 -> NOT blocked */
      addAdjustment(x, y, x, y + 1, layer, 0, true);
```

For a **vertical** layer (met2), only the first and last gcell **column** of an obstruction are
reduced; the interior columns are explicitly left at full capacity.  The same applies mirrored in
`addHorizontalAdjustments` for horizontal layers.

The OpenRAM 1.2.50 LEF writes each metal obstruction as **one giant rectangle**
(`vortex_sp_64x128_w8` met2 OBS: `RECT 0.62 0.62 703.17 367.62`).  FastRoute therefore blocked only
the left/right edge columns of that rectangle, and a vertical met2 net could tunnel straight through
the macro's middle.  That produced the 5 LR `macro_rdata` met2 shorts (bbox height exactly the OBS
height) and the through-macro global-route guides.

## Fix

`fragment_macro_obs.py` rewrites every macro OBS rectangle into strips no wider than **1.0 um**
along the perpendicular axis (vertical layers: met2/met4/li1 -> x strips; horizontal: met1/met3/met5
-> y strips).  Each strip lies within a single gcell column/row, so the first==last branch blocks it;
the union of strips is exactly the original rectangle, so the physical obstruction is unchanged.

- 64x128 OBS after fragmentation: met1 367, met2 703, met3 4790, met4 703 rects (was 1/1/179/1).
- LEF parses cleanly (`MASTER vortex_sp_64x128_w8 obs=6563`).
- All six banked macros regenerated (`build/openram/vortex-banked/*/*.lef`; originals kept as
  `*.lef.pre-frag`).

## Effect (LR, rebuilt from floorplan with the fragmented OBS)

- Global route now sends the five `g_data_slice[0].macro_rdata` nets **around** slice-5
  (bottom channel and right edge), not through its interior.
- GRT antenna repair: 5396 -> 59 antenna nets (previously it left ~803 and routed diode nets
  through the macro).
- **Detailed route: 0 DRC** (`detailedroute__route__drc_errors = 0`), finish/PSM pass
  (VDD/VSS all shapes connected, IR 0.16%/0.18%), abstract LEF/lib generated.
- Base antenna after DRT: 785 nets (the GRT repair is pre-route; the post-DRT rounds now run on
  the fragmented-OBS database).


## Reproduce

```
python3 gpu/tools/promote_macro_pins_spread.py     # boundary-only met3 pin tabs
python3 gpu/tools/fragment_macro_obs.py build/openram/vortex-banked/*/*.lef
# then a block run re-reads ADDITIONAL_LEFS at floorplan
```
