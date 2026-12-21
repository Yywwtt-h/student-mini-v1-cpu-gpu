# Final A2 Icarus SDF verification

- Netlist/SDF source: `../6_final.v.gz`, `../6_final.sdf.gz` (raw copies in
  `/home/ywt/cpu-resignoff/a2/backup_wrapperfix/`).
- Build work dir on host: `/home/ywt/cpu-resignoff/a2/sim_final_fixed/`.
- Compile: Icarus 14 `/opt/iverilog/bin/iverilog -g2012 -gspecify` with
  `cells_timing.v`, macro/SDRAM models, 13 ROM bank models (each rewritten with
  per-bit routed `sys_clk -> data[*]` rise/fall delays extracted from the final
  SDF), routed netlist and `tb_sdf.sv`.
- Build command:

```bash
python3 cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/scripts/build_sdf_sim.py \
  --results /home/ywt/cpu-resignoff/a2/backup_wrapperfix \
  --work /home/ywt/cpu-resignoff/a2/sim_final_fixed
```

- Simulator SDF adaptation: OpenSTA SDF drops timing checks/interconnect and
  macro CELL entries (SRAM + ROM); `macro_sim_model.v` honors `csb1` and holds
  the last valid read word while disabled, and applies the macro read delay
  explicitly (373/386 ps).  ROM banks are behavioral synchronous models with
  the per-bit routed macro clk-to-q delays applied explicitly.
- Annotation audit (`sdf_annotation_check.json`):
  - timing standard-cell instances: 42,423
  - annotated: 42,423
  - unannotated: 0
  - zero-arc: 0
  - SDF CELL entries: 42,423
  - excluded modeled/constant instances: 68 (15 SRAM macros, 53 `conb_1` tie
    cells; 13 ROM banks are behavioral models outside the sky130-cell regex)
- SDRAM init mapping: in `chat-work/soc/gateware`, `sim_mem.init` is the
  17-byte LiteX builder string and the four SDRAM bank arrays are
  `sim_mem_1..4.init`; `build_sdf_sim.py` maps them to `mem.init` and
  `mem_1..3.init`.  (The earlier off-by-one copy made gate firmware reject the
  prompt with status=-1 after READY.)
- Short Icarus SDF sanity run (`sim_final_fixed/sim_short.vvp`, finish at
  cycle 5000): reaches `A2_FIRST_CONSOLE_BYTE at cycle 4532`, matching the
  known-good synthesized baseline. Evidence:
  `icarus-sdf-boot-prefix-fixed.log`, `console_boot_prefix.bin`.
- Auxiliary full zero-delay Verilator gate-level run of the same final netlist
  and corrected SDRAM init files: completes the interactive chat at cycle
  10,686,632 (status=0, count=11) with the frozen 11 tokens
  `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`; instruction/ibus/dbus counts
  match RTL.  Evidence: `verilator-gate-chat-console.txt`,
  `verilator-gate-chat.log`, `verilator-gate-chat-README.md`.  This is a
  functional auxiliary check, not the Icarus SDF signoff simulation.
- Full Icarus SDF chat run:
  - command in `/home/ywt/cpu-resignoff/a2/sim_final_fixed/`:
    `/opt/iverilog/bin/vvp sim.vvp +sdf=6_final_icarus.sdf`
  - earlier run (2026-12-16) started with line-buffered stdout (`sim.log`),
    console bytes in `console.out`; stopped on 2026-12-17 at user request after
    reaching `A2_CYCLE 11100000` (~36 h CPU wall time); snapshot saved as
    `icarus-sdf-pause-sim.log`, `icarus-sdf-pause-console.txt`.  The captured
    console reached `STUDENT_CHAT_READY` / `student-mini>` but not the question
    echo or tokens.
  - Root cause of the prompt stall was found in `tb_sdf.sv` (not the netlist):
    its `ready_sr`/`done_sr` shift register widths were one byte too wide
    (19/18 bytes vs the actual 18/17-character marker strings), so
    `ready_seen` never asserts and the testbench never drives the question into
    `serial_sink_data`.  The fixed Verilator testbench (`tb_verilator2.sv`)
    already used the correct 144/136-bit widths and completes the full 11-token
    exchange.  The same width fix is now committed in `rtl/tb_sdf.sv` (used by
    `scripts/build_sdf_sim.py`).
  - The first restarted Icarus run reached `STUDENT_CHAT_READY` at cycle
    858,624 and consumed the prompt, but a testbench drive-timing bug corrupted
    the echoed question bytes (`prompt_tokens=14` instead of 8).  Driving
    `serial_sink_data/valid` on posedge in the testbench raced the routed
    clock-tree insertion (~2.4 ns from `sys_clk` to leaf flops); the sender
    was moved to negedge (7.4 ns setup / 2.6 ns hold to leaf edge) and verified
    against a delayed-capture sender test to deliver the exact 12 bytes
    `e6 a0 b9 e5 8f b7 35 3d ef bc 9f 0a`.  Evidence of the failed prompt
    run: `icarus-sdf-prompt-timing-bug-console.txt`,
    `icarus-sdf-prompt-timing-bug-sim.log` (truncated at ~1.4M cycles when the
    server restarted).
  - A fresh full Icarus SDF chat run with the negedge-driver `tb_sdf.sv` and
    corrected SDRAM init files was rebuilt from reset and run on 2026-12-20/21.
    It reached `STUDENT_CHAT_READY` at cycle 858,624, echoed the exact UTF-8
    question `根号5=？` bytes and printed `STUDENT_CHAT_BEGIN
    prompt_tokens=8` (confirming the negedge-driver fix), then reached
    `A2_CYCLE 5200000` before being paused at user request on 2026-12-21.
    Snapshot files: `icarus-sdf-pause-2026-12-21-console.txt`,
    `icarus-sdf-pause-2026-12-21-sim.log`,
    `icarus-sdf-pause-2026-12-21-status.json`; the host scheduled task was
    stopped and disabled.  No generated token or `STUDENT_CHAT_DONE` was reached
    before the pause, so full 11-token Icarus SDF completion and
    0-timing-violation audit remain pending and are NOT claimed as passed.
