export PLATFORM = sky130hd
export DESIGN_NAME = cpu_student_mini_physical_top_asic
export VERILOG_FILES = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.v \
  /a2/top/student_mini_cpu_sram_32x1024_2k.sv \
  /a2/top/student_mini_cpu_sram_32x2048_2k.sv \
  /a2/top/rom_block.v \
  /a2/top/rom_bank_bb.v \
  /a2/top/mapped_rom.v
export SYNTH_BLACKBOXES = sky130_sram_2kbyte_1rw1r_32x512_8 \
  student_mini_cpu_rom_bank_00 student_mini_cpu_rom_bank_01 \
  student_mini_cpu_rom_bank_02 student_mini_cpu_rom_bank_03 \
  student_mini_cpu_rom_bank_04 student_mini_cpu_rom_bank_05 \
  student_mini_cpu_rom_bank_06 student_mini_cpu_rom_bank_07 \
  student_mini_cpu_rom_bank_08 student_mini_cpu_rom_bank_09 \
  student_mini_cpu_rom_bank_10 student_mini_cpu_rom_bank_11 \
  student_mini_cpu_rom_bank_12
export ADDITIONAL_LEFS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_00/q00/student_mini_cpu_rom_bank_00.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_01/q01/student_mini_cpu_rom_bank_01.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_02/q02/student_mini_cpu_rom_bank_02.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_03/q03/student_mini_cpu_rom_bank_03.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_04/q04/student_mini_cpu_rom_bank_04.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_05/q05/student_mini_cpu_rom_bank_05.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_06/q06/student_mini_cpu_rom_bank_06.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_07/q07/student_mini_cpu_rom_bank_07.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_08/q08/student_mini_cpu_rom_bank_08.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_09/q09/student_mini_cpu_rom_bank_09.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_10/q10/student_mini_cpu_rom_bank_10.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_11/q11/student_mini_cpu_rom_bank_11.lef \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_12/q12/student_mini_cpu_rom_bank_12.lef
export ADDITIONAL_LIBS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_00/q00/student_mini_cpu_rom_bank_00_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_01/q01/student_mini_cpu_rom_bank_01_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_02/q02/student_mini_cpu_rom_bank_02_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_03/q03/student_mini_cpu_rom_bank_03_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_04/q04/student_mini_cpu_rom_bank_04_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_05/q05/student_mini_cpu_rom_bank_05_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_06/q06/student_mini_cpu_rom_bank_06_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_07/q07/student_mini_cpu_rom_bank_07_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_08/q08/student_mini_cpu_rom_bank_08_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_09/q09/student_mini_cpu_rom_bank_09_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_10/q10/student_mini_cpu_rom_bank_10_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_11/q11/student_mini_cpu_rom_bank_11_typ.lib \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_12/q12/student_mini_cpu_rom_bank_12_typ.lib
export ADDITIONAL_GDS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_00/q00/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_01/q01/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_02/q02/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_03/q03/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_04/q04/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_05/q05/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_06/q06/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_07/q07/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_08/q08/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_09/q09/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_10/q10/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_11/q11/6_final.gds \
  /a2/orfs/results/sky130hd/student_mini_cpu_rom_bank_12/q12/6_final.gds
export SDC_FILE = /a2/top/cpu_constraint.sdc
export DIE_AREA = 0 0 5600 5200
export CORE_AREA = 20 20 5580 5180
export PLACE_DENSITY = 0.12
export SYNTH_MEMORY_MAX_BITS = 500000
export SYNTH_MOCK_LARGE_MEMORIES = 0
export NUM_CORES = 8
export PDN_TCL = /a2/top/pdn_rb.tcl
export MACRO_PLACE_HALO = 20 20
export GPL_TIMING_DRIVEN = 0
export GPL_ROUTABILITY_DRIVEN = 0
export SKIP_CTS_REPAIR_TIMING = 0
export POST_FINAL_REPORT_TCL = /a2/top/sdf.tcl
export MACRO_PLACEMENT_TCL = /a2/top/macro-placement-routing.tcl
export PRE_IO_PLACEMENT_TCL = /a2/top/pins_sysclk_center.tcl
export SETUP_SLACK_MARGIN = 0
export HOLD_SLACK_MARGIN = 0
export TNS_END_PERCENT = 100
export SKIP_LAST_GASP = 0
export SKIP_GATE_CLONING = 0
export CELL_PAD_IN_SITES_DETAIL_PLACEMENT = 2
# Routing variant.  The local ORFS copy's global_route.tcl raises the initial
# congestion iteration cap from 30 to 60 (`-congestion_iterations 60`); with
# that patch strict global routing finishes with 0 overflow without needing
# GLOBAL_ROUTE_ARGS=-allow_congestion.
export SKIP_INCREMENTAL_REPAIR = 1
export SKIP_ANTENNA_REPAIR = 1
export RECOVER_POWER = 0
export TAPCELL_TCL = /a2/top/tapcell30b.tcl
# Routing floorplan after 2026-12-15 work (see STATUS.md):
#   * macro-placement-routing.tcl places all four data_mem_quad macros in the
#     top SRAM row, widens the ROM channels (220 um x gaps, 280 um row gap),
#     and creates hard placement blockages for the 12 narrow SRAM slits
#     (100 um gaps); standard logic is never trapped in pin-escape canyons;
#   * tapcell30b.tcl removes well taps inside those blockages;
#   * pdn_rb.tcl gives ROM banks met4 macro-grid straps, while SRAM macros
#     connect their met4 power rings directly to met5 and get no met4 macro
#     straps (which otherwise short SRAM top-edge data pins to VSS);
#   * GRT incremental repair (SKIP_INCREMENTAL_REPAIR=0) is required for real
#     routed timing; with wide ROM layout + pin buffers near macro outputs
#     (insert_macro_buffers.tcl) the strict routed result is 0 DRC (antenna
#     repair skipped in that run) with WNS -0.298 ns, hold +0.036 ns, TNS -4.41;
#   * the first clean 0-DRC + 0-antenna route was obtained on the earlier
#     layout (results/host-2026-12-15/host-routing-clean-drc-antenna.log);
#   * see results/host-2026-12-15/ and STATUS.md for the latest experiments
#     (SPEF-driven repair, buffer-chain bypass) and open timing closure work.
