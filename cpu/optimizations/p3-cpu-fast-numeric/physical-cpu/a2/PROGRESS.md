# A2 CPU — progress snapshot (post-restructure)

> **Post-restructure note (2026-12-09 18:30, committed `09a2b26`).** This
> directory lives at `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/`.
> Human entry points are `cpu/scripts/status.sh`, `cpu/scripts/start-a2.sh`,
> `cpu/scripts/stop.sh`. The WSL CPU roots are consolidated to
> `/home/ywt/cpu-resignoff/{a2,mini,orfs-flow}`. The old tool scripts in
> `gpu/tools/` were also updated: `stop_blocks_cpu.sh` / `stop_all.sh` now stop
> `/home/ywt/cpu-resignoff/...` by name, so still never run CPU work while the
> GPU flow is active. The old background automations were deleted; the CPU run
> is started by `cpu/scripts/start-a2.sh` (chip-guard: free-memory and
> duplicate-flow checks). Do not run `wsl --shutdown`.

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
| Top global/detailed placement + CTS | PASS; the 2026-12-10 legalized placement/repair recipe gives **post-CTS setup WNS +0.0732 ns, hold WNS +0.0067 ns (clean)** |
| Global routing | not re-attempted with the 2026-12-10 placement; earlier best was 5,671 overflow at 9.9% utilisation |
| Detailed route / SPEF / SDF / post-route STA | not reached |
| Icarus SDF 11-token run | not done (throughput ~30–50 cycles/s ⇒ 50–90 h) |

## What is prepared (in this repository)

* `config/config_macro.mk` — top config (15 SRAM + 13 ROM hard macros, die
  5600x4800, `PLACE_DENSITY=0.12`, detail pad 2, `SKIP_CTS_REPAIR_TIMING=0`).
* `config/macro-placement.tcl` — 15 SRAM + 13 ROM macro placement.
* `config/pdn.tcl` — PDN with the met4 straps required by the ROM met5 pins.
* `config/tapcell30.tcl`, `config/pins_bottom.tcl`, `config/rom_block.sdc`
  (bank SDC; the top SDC is `cpu/sources/integration/student-mini/cpu_constraint.sdc`).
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

## Restart rules (post-restructure)

The two pre-restructure automations were deleted.  Supported ways to start:

* `wsl -e bash cpu/scripts/start-a2.sh` — starts `scripts/host/cpu_close_timing.sh`
  detached; `shared/tools/chip-guard.sh cpu` refuses when the GPU flow is active,
  when another CPU flow is already running, or when free memory is below 3 GiB
  (`CO_RESIDENT=1` allows deliberate co-residency).
* `scripts/host/gpu_guard.sh` — optional guard: waits for 30 min of GPU idleness
  and >= 4 GiB free, then invokes `start-a2.sh`; it is idempotent and stops
  launching once `/home/ywt/cpu-resignoff/a2/DONE` exists.

## Resume checklist after the directory move

Paths were already re-pointed in restructure commit `09a2b26`.  Remaining steps:

1. (only if the tree moves again) Regenerate host configs from this tree's
   `config/` with the mapping `/a2/top/ -> <a2 root>/top/`,
   `/a2/orfs/results/ -> <work root>/results/`.
2. Ensure the ORFS flow copy exists at
   `/home/ywt/cpu-resignoff/orfs-flow/flow` (host needs `OPENROAD_EXE` and
   `YOSYS_EXE`).
3. Run when the GPU flow is idle (its stop scripts now also match
   `/home/ywt/cpu-resignoff/...`).
4. Acceptance for the current goal: post-CTS `worst_slack -max >= 0` and
   `worst_slack -min >= 0`; then post-route `6_report` setup/hold WNS >= 0.

## GPU-side constraint (unchanged)

The GPU flow runs in `/home/ywt/src/orfs-clean-aabf2a` with its own work dirs.
Do not start CPU compute while it is active; its controller scripts stop CPU
work by path name and delete the CPU results tree. The guard enforces a
30-minute idle window before starting anything.

## 2026-12-16 handoff update

CPU A2 routed closure is complete. Initial routed SPEF STA was setup
+0.0284146 ns / hold +0.1186369 ns (TNS 0), DRC 0, antenna 0.

Later on 2026-12-16 a functional bug was found in the 2 KiB SRAM wrapper RTL
(stale registered `sel_r` used in `csb1` gating and missing read-enable hold),
which prevented the gate netlist from booting.  A physical ECO fixed the
wrapper connectivity and added two `mux2_1` cells plus one tie-low cell,
rerouted 11 nets (0 DRC, 0 antenna), and regenerated the final artifacts.
Final raw state: `/home/ywt/cpu-resignoff/a2/backup_wrapperfix/`; compressed
copies and logs: `results/final-2026-12-16/`.  Final routed SPEF OpenSTA:
setup WNS +0.0290319 ns / hold WNS +0.1187213 ns (TNS 0), DRC 0, antenna 0.

Icarus SDF build (`sim_final_fixed/`) now includes per-bit ROM macro clk-to-q
delays extracted from the SDF and honors SRAM `csb1` hold behavior.  Annotation
audit: 42,423 timing standard cells annotated, 0 unannotated, 0 zero-arc
(68 modeled/constant exclusions: 15 SRAM + 53 `conb_1`; 13 ROM bank models
outside the regex).  Short SDF run confirms first console byte at cycle 4532.
The SDRAM init mapping was also corrected (`sim_mem_1..4.init` are the four
SDRAM banks; `sim_mem.init` is the 17-byte builder string).  With that fix, an
auxiliary zero-delay Verilator gate-level run of the same final netlist
completes the full 11-token chat at cycle 10,686,632 (status=0; tokens match).
The full Icarus SDF run remains long-running in `sim_final_fixed/`
(~40 cycles/s; many days for ~10.7M cycles).  It was stopped at user request on
2026-12-17 at `A2_CYCLE 11100000`; console snapshot reached
`STUDENT_CHAT_READY` / `student-mini>` but never sent the question because
`rtl/tb_sdf.sv`'s ready/done shift-register widths are one byte too large.
Apply the same width fix used in `tb_verilator2.sv` before the next long run.
See `STATUS.md` for the full closure sequence and remaining CPU matrix/report
gaps.
