# A2 flat physical rebuild status

## Chosen path

- upstream `VexRiscv_Full.v` (4K I/D caches) instead of the missing exact
  `VexRiscv_Full_4k.v`;
- new flat SoC RTL, no baseline 25-bank physical hierarchy;
- new interactive firmware ROM inside the flat RTL;
- new physical implementation, new SDF, Icarus full 11-token, zero timing
  violations.

## Completed new-RTL preparation

The project's own boundary/reset/storage scripts were run against the
interactive `chat-work` RTL:

```text
cpu-boundary/ccb35c4dc917db4ae44565b7f8212a6ba75f7f22c66b037cfb0b6019b41a28fa
  boundary.v / boundary.json
  extraction_complete = true

cpu-reset-continuation/649a6b9a58419eac6d1c530c3bdfb4f08381fad0a098d1a139991139f1a2a2ca
  RESET_STORAGE_PROJECTION_STAGE_PASS
  cpu-asic.v

cpu-storage/2ee65c485f7acf095fffcee8457fa801403f8969324a880eaa104322ba8c71ae
  SYNCHRONOUS_STORAGE_INVENTORY_STAGE_PASS
  storage.il / memories.json
```

The flat boundary contains the interactive firmware ROM (`rom`, 12,865 words)
and the CPU local memories.  The upstream Full RTL hash differs from the
baseline manifest hash; this is recorded as the accepted A2 deviation.

## Toolchain installed in WSL

- Icarus Verilog 12.0
- OpenJDK 17
- sbt 1.10.11
- Podman
- OpenROAD/ORFS container: `openroad/flow-ubuntu22.04-builder:latest`
- OpenLane container: `efabless/openlane:1.0.0` (does not contain sky130A PDK)
- OpenRAM stable (downloaded and runnable)
- Magic, Netgen, ngspice
- `vortex_sp_32x1024_w4` OpenRAM config written
  (`word_size=32`, `num_words=1024`, `1rw1r`, `write_size=4`)

## Current blocker

`map_student_mini_cpu_storage.py` needs real SRAM macro views:

```text
vortex_sp_32x1024_w4.lef
vortex_sp_32x1024_w4_TT_1p8V_25C.lib
vortex_sp_32x1024_w4.gds
```

OpenRAM starts but stops at:

```text
Did not find /root/gf/pdk/sky130A/libs.tech/ngspice/sky130.lib.spice
```

The OpenLane 1.0.0 image does not include the full sky130A PDK.  Docker Hub
access became flaky when trying the newer OpenLane CI image.  Without the
full PDK, the real macro cannot be generated; a behavioral model or synthetic
LIB would violate the 0-violation SDF requirement.

## Next required input

Provide or install a full **sky130A** PDK, then:

1. set `PDK_ROOT` to the PDK root;
2. run OpenRAM config `32x1024_1rw1r.py` with `-p vortex_sp_32x1024_w4`;
3. use the generated LEF/LIB/GDS in `map_student_mini_cpu_storage.py`;
4. continue synthesis/P&R/STA/SDF/Icarus.

No physical P&R or SDF result is claimed yet.
