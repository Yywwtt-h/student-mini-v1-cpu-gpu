# CPU A2 routed closure — 2026-12-16

This directory records the final routed CPU A2 state after timing, DRC,
antenna, and SRAM-wrapper functional ECO closure on the wide-ROM / 15-SRAM-macro
floorplan.

## Final sign-off snapshot

All numbers below are from the final routed database (`5_2_route.odb`,
preserved on host as
`/home/ywt/cpu-resignoff/a2/backup_wrapperfix/5_2_route.odb`) and its OpenSTA
SPEF extraction.

| Check | Result | Evidence |
|---|---:|---|
| Setup WNS (routed SPEF) | **+0.0290319 ns** | `eco_wrapper_sta.log` |
| Setup TNS | **0.0 ns** | `eco_wrapper_sta.log` |
| Setup violating endpoints | **0** | `eco_wrapper_sta.log` |
| Hold WNS (routed SPEF) | **+0.1187213 ns** | `eco_wrapper_sta.log` |
| Hold TNS | **0.0 ns** | `eco_wrapper_sta.log` |
| Detailed-route DRC | **0 violations** | `eco_wrapper_route.log`, empty `eco_wrapper_drc.rpt` |
| Antenna | **0 net / 0 pin violations** | `final_check_antenna.log`, `eco_wrapper_route.log` (`ANT_RC=0`) |
| Final design area | 8,191,850 um^2 (29% utilization) | `eco_wrapper_finish.log` |

The final finish step writes `6_final.v/sdf/spef/def/sdc` successfully; the only
make error is the subsequent GDS merge target, because the host has no
KLayout/ROM-bank `6_final.gds`. Raw final artifacts are preserved on host at
`/home/ywt/cpu-resignoff/a2/backup_wrapperfix/`; compressed copies are in this
directory (`6_final.v.gz`, `6_final.sdf.gz`, `6_final.spef.gz`,
`6_final.def.gz`, and raw `6_final.sdc`).

## Closure sequence

1. **Baseline restore** (`backup_iter1`): setup -0.298 ns, hold +0.036 ns,
   0 DRC, antenna repair skipped.
2. **ECO1/ECO2/ECO3** and three antenna repair rounds: closed setup/hold
   (+0.0284 ns / +0.1186 ns), DRC 0 and antenna 0.  However, gate-level
   simulation of that netlist showed no console output because the 2 KiB SRAM
   wrapper RTL had a functional bug:
   - the bank read enable (`csb1`) was gated by the *old* registered `sel_r`
     while the macro address pins saw the *current* read address, so a read
     crossing bit 9 selected the wrong bank;
   - the old wrapper's `read_live`/`held_data` hold path had been dropped, so
     `read_data` could change while `read_enable` was low, changing cache
     pipeline behavior.
   The first observable divergence from the known-good synthesized baseline was
   at cycle 628; forcing the old hold to disabled reproduced the new failure.
3. **Wrapper functional ECO** (`scripts/host/eco_wrapper_fix_apply.tcl`):
   - rewired IBus cache data bank0/bank1 `csb1` to the shared `~read_enable`
     net `_06542_`, D-cache data bank0/bank1 `csb1` to `net1425`, and
     `sram.0.0` bank0..3 `csb1` to a new local tie-low `conb_1` cell/net
     (`eco_sram_csb1_tie` / `eco_sram_csb1`);
   - added `mux2_1` cells `eco_ib_sel_mux` and `eco_dc_sel_mux` before the two
     `sel_r` DFFs so `sel_r` holds while `read_enable` is low;
   - cleaned the 13 dead old `csb1` driver gates/nets;
   - legalized placement (1 cell displaced 0.0 um average / 2.7 um max) and
     rerouted the 11 affected nets with `detailed_route`: 0 DRC, 0 antenna.
   - Updated `rtl/student_mini_cpu_sram_32x1024.sv` and `..._2048.sv` to the
     corrected wrapper behavior.
   - Regenerated `6_final.v/sdf/spef/def/sdc`; OpenSTA on the new routed SPEF:
     setup WNS **+0.0290319 ns**, hold WNS **+0.1187213 ns**, TNS 0 both,
     0 violating endpoints.

## Icarus SDF verification

`scripts/build_sdf_sim.py` now:

- copies and compiles the 13 behavioral ROM bank models and applies each bank
  macro's per-bit routed `sys_clk -> data[*]` rise/fall delays from the final
  SDF (data[0]/data[1], which have no timing arcs in the macro liberty, use the
  bank mean delay);
- uses the updated `rtl/macro_sim_model.v`, whose SRAM read outputs update only
  when `csb1` is low (holding the last valid word while disabled), matching the
  corrected wrappers.

The simulator SDF (`sim/6_final_icarus.sdf`) drops timing checks/interconnect
and macro CELL entries (SRAM + ROM); the metrics models above apply the macro
delays explicitly.  OpenSTA/SPEF remains the timing signoff.

Annotation audit (`sim/sdf_annotation_check.json`):

- timing standard-cell instances: **42,423**
- annotated: **42,423**
- unannotated: **0**
- zero-arc: **0**
- excluded modeled/constant instances: **68** (15 SRAM macros, 53 `conb_1`
  tie cells; 13 ROM bank behavioral models are outside the sky130-cell regex)
- SDF CELL entries: **42,423**

Short Icarus SDF run on the final netlist/SDF reaches the first console byte at
**cycle 4532**, matching the known-good baseline
(`sim/icarus-sdf-boot-prefix-fixed.log`, `sim/console_boot_prefix.bin`).

The SDRAM init mapping in `build_sdf_sim.py` was also corrected: in
`chat-work/soc/gateware`, `sim_mem.init` is the 17-byte LiteX builder string
and the four SDRAM bank arrays are `sim_mem_1..4.init` (the old script copied
`sim_mem.init` to `mem.init` and dropped bank 3, which made the gate firmware
reject the prompt with status=-1 after READY).  With the corrected mapping, an
auxiliary zero-delay Verilator gate-level run of the same final netlist
completes the full interactive exchange in 10,686,632 cycles with the frozen
11 tokens `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`, status=0
(`sim/verilator-gate-chat-console.txt`).  This is an auxiliary functional proof;
the timing-signoff simulation remains Icarus SDF.

The first full 11-token Icarus SDF chat run in
`/home/ywt/cpu-resignoff/a2/sim_final_fixed/` (corrected SDRAM init files) was
stopped on 2026-12-17 at user request after reaching `A2_CYCLE 11100000`
(~36 h CPU wall time); the console snapshot reached `STUDENT_CHAT_READY` and
`student-mini>` (`sim/icarus-sdf-pause-console.txt`,
`sim/icarus-sdf-pause-sim.log`) but did not send the question because
`tb_sdf.sv`'s `ready_sr`/`done_sr` shift registers were one byte wider than the
18/17-character markers, so `ready_seen` never asserted.  The fixed
`tb_verilator2.sv` uses the correct 144/136-bit widths and completes the
11-token exchange in the auxiliary Verilator run.  The same width fix is now
applied to `rtl/tb_sdf.sv` (used by `scripts/build_sdf_sim.py`), and a fresh
full Icarus SDF chat run was restarted.  That run reached READY at cycle
858,624 but exposed a second testbench timing bug: driving
`serial_sink_data/valid` on posedge raced the routed clock-tree insertion
(~2.4 ns), corrupting echoed question bytes (`prompt_tokens=14`; snapshot in
`sim/icarus-sdf-prompt-timing-bug-console.txt`/`.log`).  The sender is now
driven on negedge (verified against a delayed-capture model to deliver exactly
the 12 frozen question bytes), and a fresh full Icarus SDF run was rebuilt and
run on 2026-12-20/21.  That run reached READY at cycle 858,624, echoed the exact
question bytes and printed `STUDENT_CHAT_BEGIN prompt_tokens=8`, then reached
`A2_CYCLE 5200000` before being paused at user request on 2026-12-21 (snapshot
in `sim/icarus-sdf-pause-2026-12-21-*`; host task stopped/disabled).  No token
or `STUDENT_CHAT_DONE` had been printed yet, so final Icarus SDF
token/timing-violation completion is still pending and not claimed.

## Reproduced host scripts

Copied to `scripts/host/`:

- `eco_apply_1.tcl`, `eco_apply_2.tcl`, `eco_apply_3.tcl`
- `eco_wrapper_fix_apply.tcl` (functional wrapper ECO)
- `ant_repair_round.tcl`, `ant_route_generic.tcl`,
  `ant_route_generic_noguide.tcl`, `ant_collect_generic.tcl`,
  `diff_pos_generic.py`
- `sta_report.tcl`, `check_antenna.tcl`, `run_finish_db.sh`
