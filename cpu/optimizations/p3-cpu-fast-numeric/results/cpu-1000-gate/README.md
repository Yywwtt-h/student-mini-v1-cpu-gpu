# CPU full 1000-case routed-netlist gate matrix (P3 fast-numeric scalar kernel)

Date: 2026-12-20

This directory records a **same-netlist, same-toolchain before/after replay of
all 1000 CPU cases** (P1/P2/P3, seeds 1-10) on the **final A2 routed CPU
netlist** `6_final.v` (uncompressed netlist SHA-256
`70ccf7857683a948b32a80602de488075868bb97e2224cf8555d099f4de9e0e0`, equal to
the decompressed checked-in `physical-cpu/a2/results/final-2026-12-16/6_final.v.gz`,
gzip SHA-256 `1020239dc6dc6a8cda84cae3ed1ce321b68f2124afca4fdcf50a2cfa2f17fc19`).

## Method and honest scope

- **Gate engine**: Verilator 5.032 `--binary -O2` zero-delay functional gate
  simulation of the final routed netlist `6_final.v`
  (`cpu_student_mini_physical_top_asic`) with the final A2 functional
  `cells_timing.v`, `macro_sim_model.v` (15 SRAM macros / routed macro model)
  and `sdram_model.v`; UART console captured by
  `tools/scalar_1000_gate_tb.sv`.
- **ROM banks**: 13 behavioral ROM-bank models generated for each arm from that
  arm's exact scalar-1000 RTL build `soc/gateware/sim_rom.init` words
  (baseline 10,440 words; optimized 10,744 words; both padded to 13 x 1024
  words). BIOS SHA-256 baseline
  `392c8b097b9c7ba4ab7e90694b743fceb47edad579ccb7bf3bf9cf240540f8bd` and
  optimized `6908809862d75822373e155311cef4b627e78b1d2811677ed2d0fac4b711bd9c`
  are the same firmware binaries as the RTL 1000 replay.
- **SDRAM input images**: the four SDRAM bank init files from the RTL build
  `sim_mem_1..4.init` mapped to `mem.init` / `mem_1..3.init` exactly as in the
  final A2 chat run (`sim_mem.init` is the 17-byte LiteX builder string and is
  not an SDRAM bank). Per-arm `inputs.json` records all hashes.
- **Both arms use the identical final routed netlist, macro/SDRAM models, TB
  and Verilator flags**; only the firmware ROM-bank words and SDRAM input-image
  init files differ (`software/student_mini_scalar.c` baseline vs optimized,
  same scratch `scalar_mini_bios` scaffold as `results/cpu-1000-rtl/`).
- **Scope boundary**: this is a **zero-delay functional gate-level** replay of
  the routed netlist, not an SDF timing simulation. Timing signoff is provided
  separately by the final A2 OpenSTA/SPEF signoff (setup WNS
  `+0.0290318888 ns`, hold WNS `+0.1187212584 ns`, DRC 0, antenna 0) and the
  Icarus SDF annotation/short run; the full 11-token Icarus SDF timing run is
  still pending and is not claimed here. `release/`, CPU RTL and frozen assets
  were not modified.

## Results (per-case cycles, uniform geometric mean over 1000 cases)

| Slice | Cases | Baseline cycles sum | Optimized cycles sum | Cycle geomean speedup | Instructions change | I-bus bytes change | D-bus bytes change |
|---|---:|---:|---:|---:|---:|---:|---:|
| All 1000 | 1000 | 41,400,352 | 27,900,930 | **1.34205x (+34.20%)** | -34.96% | -24.89% | -51.75% |
| P1 | 330 | 6,942,163 | 5,666,881 | **1.18770x (+18.77%)** | -13.93% | -28.99% | -38.00% |
| P2 | 340 | 11,183,015 | 7,118,454 | **1.42127x (+42.13%)** | -33.36% | -17.85% | -66.46% |
| P3 | 330 | 23,275,174 | 15,115,595 | **1.42945x (+42.94%)** | -42.97% | -25.83% | -44.52% |

- Arithmetic mean speedup 36.33%, median 34.16%, min -6.88% (single slower
  case), max +144.12%. Faster cases 999, equal 0, slower 1.
- Single slower case: ordinal 281 = `P1-MINI-29` seed 2
  (`scale-negative-inf`, `NUMERIC_ERROR` early return): 1,300 -> 1,396 cycles
  (cycle +7.38%, speedup -6.88%); instructions 591 -> 591, D-bus bytes
  312 -> 540.
- **Correctness**: baseline and optimized gate outputs/status/primitive/
  selection match frozen golden `cpu/assets/data/golden/vectors.jsonl`
  **1000/1000** each; optimized matches the frozen `cpu.jsonl` baseline record
  fields 1000/1000. Checklist category pass both arms:
  `A2.1_basic_01_12` 360/360, `A2.2_boundary_13_24` 360/360,
  `A2.3_layout_illegal_25_30` 180/180, `A2.4_protocol_31_plus` 100/100.
- **Gate vs RTL**: all 1000 cases have **identical** cycles, instructions,
  ibus_bytes and dbus_bytes to `results/cpu-1000-rtl/cpu-1000-rtl.json`
  (`gate_vs_rtl.all_1000_identical=true`, `differing_fields=[]`); gate per-case
  cycle geomean equals RTL **1.3420476634339902x**.

### Simulation runtime / B4.2 note

These are functional-simulation metadata, not performance metrics:

| Arm | Verilator TB sim cycles (boot + UART printing + 1000 cases) | Console bytes | Wall elapsed (1 thread) | Max RSS |
|---|---:|---:|---:|---:|
| baseline | 128,525,333 | 210,222 | 1697.04 s (28:17.04) | 268,328 KB |
| optimized | 114,964,838 | 209,793 | 1500.68 s (25:00.68) | 268,468 KB |

The testbench sim cycles are dominated by UART serial output of the 1000
`STUDENT_CPU` lines; the firmware per-case kernel cycle counters sum to
41,400,352 (baseline) / 27,900,930 (optimized), which are the D.1 numbers.

## Raw logs and provenance

- `raw/baseline_console.log`, `raw/optimized_console.log`: complete
  `STUDENT_CPU ordinal=...` (1000 lines each) + `STUDENT_CPU_COMPLETE count=1000`
  transcripts captured from the routed netlist UART.
- `raw/{baseline,optimized}_compile.log`: Verilator build logs (warnings only;
  exit 0).
- `raw/{baseline,optimized}_run.log`: simulation transcripts including
  `SCALAR_DONE at cycle ... bytes=...`, Verilator `$finish`/walltime and
  `/usr/bin/time -v` records.
- `raw/{baseline,optimized}_inputs.json`: per-arm ROM/SDRAM/BIOS/netlist hashes.
- `raw/tb_scalar.sv`: exact testbench copied from
  `tools/scalar_1000_gate_tb.sv` (identical to both arm dirs).
- `raw/SHA256SUMS`: SHA-256 of the 9 raw files (absolute `/mnt/c` paths as in
  `results/cpu-1000-rtl/raw/SHA256SUMS`).
- `provenance.json`: toolchain, final netlist hashes, model hashes, source
  hashes, per-arm firmware/ROM/SDRAM/ROM-bank-model/log hashes, elapsed/sim
  cycle metadata and protocol notes.
- `cpu-1000-gate.json`: generated by
  `cpu/submission/scripts/analyze_cpu_1000_gate.py`; contains all per-case rows,
  by-operator summaries, mismatch lists (empty) and gate-vs-RTL checks.

## Reproduction

Prepared WSL host prerequisites: final A2 Verilator build dir
`/home/ywt/cpu-resignoff/a2/verilator_fixed` (`6_final.v`, `cells_timing.v`,
`macro_sim_model.v`, `sdram_model.v`) and the scalar-1000 RTL scratch builds under
`/home/ywt/cpu-resignoff/scalar-1000/sources/build/student-mini/cpu/<input-sha>/`.
Run:

```bash
bash cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_gate.sh --arm both
python3 cpu/submission/scripts/analyze_cpu_1000_gate.py \
  --baseline-log  cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/baseline_console.log \
  --optimized-log cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/optimized_console.log \
  --rtl-json      cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json \
  --metadata      cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/provenance.json \
  --out           cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json
```

`prepare_cpu_1000_gate.py` deterministically regenerates the 13 ROM banks,
`rom_block.v`, SDRAM init mapping and `inputs.json` for each arm and verifies
that host `6_final.v` equals the decompressed checked-in final A2 netlist.
