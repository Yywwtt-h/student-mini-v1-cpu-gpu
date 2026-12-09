# A2 CPU — progress snapshot before directory restructure

> **Post-restructure note (2026-12-09 18:30).** This directory now lives at
> `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/`. New human entry points are
> `cpu/scripts/status.sh`, `cpu/scripts/start-a2.sh`, `cpu/scripts/stop.sh`.
> `cpu_close_timing.sh` has its repository result path rewritten to the new location. The
> WSL CPU roots were consolidated to `/home/ywt/cpu-resignoff/{a2,mini,orfs-flow}`; the
> old `/home/ywt/{cpu-a2,cpu-flow,mini/a2}` paths are gone. The GPU controller that used to
> kill CPU work is now under `gpu/tools/`; still check that the GPU is idle and that memory
> is available before resuming, and never run `wsl --shutdown`.

Timestamp: 2026-12-09 18:20 CST
Branch: `p3-fast-numeric`
Last commit before snapshot: `dd87ff2` (this file adds the snapshot)

All CPU compute has been stopped. Both background automations that could
restart it are **paused** (see below). No CPU process was running at snapshot
time; the GPU block flows were left untouched.

## What is complete (verified earlier, artifacts may have been deleted since)

| Item | State |
| --- | --- |
| Interactive firmware ROM (12,865 x 32 words, 13 banks) | built; each bank swept at gate level, 0 errors, words == `sim_rom.init` |
| 13 ROM bank hard macros (500 x 500) | routed once, LEF/LIB/GDS produced; **deleted twice by the GPU-side controller** (`rm -rf /home/ywt/mini/a2/orfs`; historical path, now under `/home/ywt/cpu-resignoff/mini/a2/orfs`) |
| SRAM macro choice | 15 x `sky130_sram_2kbyte_1rw1r_32x512_8`; 32x1024 = 2 depth-selected macros, 32x2048 = 4 (wrappers in `rtl/`) |
| 128x256 macro | rejected: its ~2000 tiny met3 `vdd`/`gnd` pins make `pdngen` allocate without bound (>14 GB, no progress) |
| Top floorplan + PDN (15 SRAM + 13 ROM macros) | PASS in 13 s / 0.9 GB after adding met4 straps in the macro PDN grid |
| Top global/detailed placement + CTS | PASS; CTS (repair skipped) setup WS −3.83 ns, hold WS −2.17 ns |
| Global routing | not converged; best overflow 5,671 at 9.9% utilisation (density 0.12 + 2 detail-placement pads) |
| Detailed route / SPEF / SDF / post-route STA | not reached |
| Icarus SDF 11-token run | not done (throughput ~30–50 cycles/s ⇒ 50–90 h) |

## What is prepared (in this repository)

* `config/config_macro.mk` — top config (15 SRAM + 13 ROM hard macros, die
  5600x4800, `PLACE_DENSITY=0.12`, detail pad 2, `SKIP_CTS_REPAIR_TIMING=0`).
* `config/macro-placement.tcl` — 15 SRAM + 13 ROM macro placement.
* `config/pdn.tcl` — PDN with the met4 straps required by the ROM met5 pins.
* `config/tapcell30.tcl`, `config/pins_bottom.tcl`.
* `rtl/student_mini_cpu_sram_32x1024.sv`, `..._2048.sv` — 2 KiB macro wrappers.
* `rtl/rom_block.v`, `rtl/rom_bank_bb.v`, `rtl/student_mini_cpu_rom_bank_NN.v`,
  `rtl/mapped_rom.v` — exact top inputs.
* `scripts/host/cpu_close_timing.sh` — full resumable timing-closure run:
  rebuild banks → top synth/floorplan/place/CTS (repair enabled) →
  `repair_timing` loop until setup **and** hold WNS ≥ 0 → try GRT/route/6_report;
  copies JSON/STA evidence back here.
* `scripts/host/gpu_guard.sh` — waits for 30 min of GPU idleness, then starts
  `cpu_close_timing.sh` once (idempotent, resumable).

## Live state outside the repository (will move with the restructure)

* `/home/ywt/cpu-resignoff/a2/` — neutral CPU work root used by the guard: `top/` (inputs),
  `cfg/` (host-path configs), `work/` (ORFS results), `status.log`, `guard.log`.
* `/home/ywt/cpu-resignoff/orfs-flow/flow/` — copy of the host ORFS flow (no KLayout on host;
  GDS merge deferred; LEF/LIB/SDF/SPEF/STA do not need it).
* `/home/ywt/cpu-resignoff/mini/a2/top/` — original inputs (still intact).
* `/home/ywt/cpu-resignoff/mini/a2/orfs/` — CPU results tree; deleted by the GPU controller,
  currently empty/nonexistent.

## Paused automations (do not run during the restructure)

| id | name | trigger | status |
| --- | --- | --- | --- |
| `aut_259ba0fd7001JtUYOdy4dg5KSh` | CPU timing closure after GPU idle | every 5 min | **paused** |
| `aut_259bae992001cjuZ67x8EEay0m` | CPU timing closure check-in | at 18:35 | **paused** |

Resume after the restructure with the automation tools, or simply run
`scripts/host/cpu_close_timing.sh` in a free window.

## Resume checklist after the directory move

1. Re-point the paths in `scripts/host/cpu_close_timing.sh`:
   `ROOT`, `FLOW`, `CFG`, `WORK`, the repo results path, and the
   `/home/ywt/cpu-resignoff/a2/top/...` liberty/input paths.
2. Re-point the paths in `scripts/host/gpu_guard.sh` (`ROOT`, script path).
3. Regenerate host configs from this tree's `config/` with the mapping
   `/a2/top/ → <new a2 root>/top/`, `/a2/orfs/results/ → <new work root>/results/`
   (the repository configs use the container `/a2/...` prefix).
4. Ensure the ORFS flow copy exists at the new `FLOW` path (any recent ORFS
   tree with `sky130hd` works; host needs `OPENROAD_EXE` and `YOSYS_EXE`).
5. Run when the GPU controller is idle (it `pkill`s `mini/a2`, `orfs-cpu`,
   `cpu-flow`, `cpu-a2` and deletes `/home/ywt/cpu-resignoff/mini/a2/orfs`).
6. Acceptance for the current goal: post-CTS `worst_slack -max >= 0` and
   `worst_slack -min >= 0`; then post-route `6_report` setup/hold WNS >= 0.

## GPU-side constraint (unchanged)

The GPU flow runs in `/home/ywt/src/orfs-clean-aabf2a` with its own work dirs.
Do not start CPU compute while it is active; its controller scripts stop CPU
work by path name and delete the CPU results tree. The guard enforces a
30-minute idle window before starting anything.
