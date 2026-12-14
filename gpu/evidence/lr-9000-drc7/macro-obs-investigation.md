# LR macro-OBS routing investigation (2026-12-12)

## What changed and what stayed

1. **Boundary-only macro pins** (original internal met3 PORTs removed, only the two met3
   boundary tabs remain; 890 internal shapes dropped, 0 pins left empty).  LR was re-flowed
   from floorplan with these LEFs: DRC **5 → 7** (same class, not fixed).
2. The 7 violations are all `Short` of a routed **met2** net against a `vortex_sp_64x128_w8`
   instance, bbox height equal to the macro's met2 obstruction height.  This is *not* pin
   access: the nets are routed **through** the macro's met2 OBS.
3. The routed DEF confirms it: `macro_rdata[0]` of slice-0 has
   `met2 ( 290950 441600 ) ( * 812260 )` — a vertical met2 wire straight through slice-5
   (footprint `18760,444240 .. 722550,812480`), whose met2 OBS is
   `19380,444860 .. 721930,811860` (master `0.62,0.62 .. 703.17,367.62`).
4. The **global-route guide itself** carries the crossing:
   `macro_rdata[0]  met2 289800 414000 296700 862500` (guide format `x1 y1 x2 y2 layer`).
   So global route produced the through-macro corridor, not detailed route deviating.
5. `block->getMinRoutingLayer()=2`, `max=5` (met1..met4), and the macro OBS are present on
   met1/met2/met3/met4.  FastRoute is used (`GLOBAL_ROUTE_USE_CUGR=0`).  The OpenROAD source
   path `GlobalRouter::findInstancesObstructions` does add macro obstructions per layer
   (`master->isBlock()`, `getObstructions()`, transform applied, `applyObstructionAdjustment`),
   yet the generated guide crosses the met2 OBS.

## Antenna repair is not the cause

A GRT run with `SKIP_ANTENNA_REPAIR=1` (no GRT diodes/jumpers; 33:58 elapsed) still produces
through-macro guides for the same nets.  Disabling it only moved some corridors from the macro
interior to its edges.  So the issue is in the base global-route / OBS handling, not
`repair_antennas`.

## Frozen view

The frozen physical package used macro abstracts from `gpu-cut-synthesis`, not the rebuilt
`build/openram/vortex-banked` views.  A filesystem search found only two `vortex_sp_64x128_w8.lef`
copies: the pristine OpenRAM one (`openram/out/`) and our promoted one.  The frozen macro view is
not present locally, so it cannot be re-used.

## Consequence

With the rebuilt OpenRAM abstract, global route routes a few nets through the macro's met1..met4
obstruction and detailed route stabilises on ~7 met2 shorts.  This is a macro-view/global-route
artifact, not congestion (the block is at 21% utilization).  The frozen flow did not see it because
its macro abstracts/placement differ; DRC=0 at the block level is therefore not reproducible with
the views available in this workspace, independently of the timing ECO work.
