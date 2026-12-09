# CPU physical / gate-level status

## A2 independent implementation

The new A2 flat physical implementation lives in [`a2/`](a2/README.md).  It
rebuilds the boundary from the interactive `chat-work` RTL, maps the CPU
memories onto the published OpenRAM 32x512 macro through banked wrappers,
embeds the 12,865-word interactive firmware as 13 synthesised ROM banks, and
drives ORFS `sky130hd` at 100 MHz.  Current state and blockers are recorded in
[`a2/STATUS.md`](a2/STATUS.md).

## A1 (baseline physical top)

A1: the CPU netlist is unchanged.  The optimization is the firmware/C P3 fast
numeric path plus the interactive chat runtime.  Physical implementation is the
delivered `physical/cpu/top` netlist plus the 25 ROM banks and the new firmware.

## What is already built

In WSL (Ubuntu, 7.6 GiB RAM):

- SKY130HD standard-cell functional models from
  `google/skywater-pdk-libs-sky130_fd_sc_hd`;
- a local functional-only wrapper set (the PDK behavioral models use Verilog
  UDP tables that Verilator 5.032 does not support);
- 25 `student_mini_cpu_rom_bank_*` gate netlists;
- a functional OpenRAM `vortex_sp_32x1024_w4` model for the CPU cache macro;
- a Migen-generated `SDRAMPHYModel` model initialized from the native image;
- a zero-delay Verilator gate-level testbench:
  - `rtl/phys_tb.sv`
  - `rtl/phys_tb.cpp`

Verilator build result:

```text
Built from 646.035 MB sources in 355 modules
Walltime 114.6 s
alloced 2295.7 MB
```

The gate-level netlist elaborates and compiles successfully.

## Gate-level boot test result

The physical top was reset and clocked for **10,000,000 cycles** with the SDRAM
model loaded from the `sqrt5-image` init files.  The serial monitor captured
only one byte (a NUL/start artifact), no BIOS banner and no
`STUDENT_NATIVE_*`/`STUDENT_CHAT_*` output.

Therefore the delivered `physical/cpu/top` **does not yet boot the interactive
firmware in this testbench**.  This is a real blocker, not a passing result.

Likely causes to resolve:

1. The delivered physical top's fixed ROM is a baseline/replay firmware, not
   the native Nano chat firmware.  This is now directly observable: physical
   ROM bank 0 word 0 is `0x0b00006c`, while the interactive chat BIOS
   `sim_rom.init` word 0 is `0x0b00006f`.  They are different builds.
2. The physical top may boot from SDRAM with a program image rather than the
   model image; our SDRAM init currently contains the native model image at
   offset 0.
3. The serial/UART stream or reset polarity may differ from the RTL SoC;
   both reset polarities were tried, with no output.
4. The physical top may expect a serial-boot application (a standalone binary
   loaded into SDRAM) instead of a self-contained BIOS ROM.
5. `sim_trace` remained constant high, so the gate-level testbench currently
   has no evidence of CPU execution progress.

## Consequence for A1

A1 is satisfied for the **firmware/RTL functional** side:

- CPU netlist unchanged;
- interactive chat runs on the CPU RTL;
- Q&A latency measured at 9,663,201 cycles (96.63 ms at 100 MHz).

A1 is **not yet satisfied for the gate-level full 11-token Q&A**:

- the gate-level netlist compiles;
- the boot/serial path is not yet established;
- we cannot claim a post-layout Q&A transcript from the delivered physical top
  until the ROM/boot path is resolved.

## Next decision

To finish gate-level Q&A we need one of:

- **A1-serial-boot**: confirm/construct a serial-boot application that loads the
  interactive firmware into SDRAM while leaving the CPU netlist/ROM unchanged;
- **A1-ROM-rebuild**: rebuild the ROM bank contents with the interactive
  firmware, which changes the physical ROM netlist and is no longer strict A1;
- **A1-reference-boot**: use the existing CPU boundary replay reference to
  establish the intended ROM/SDRAM boot sequence, then replay the same sequence
  into the physical top.

Without one of these, the honest status is: **gate-level build complete, boot
blocked**.
