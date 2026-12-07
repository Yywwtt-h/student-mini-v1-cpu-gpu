export PLATFORM = sky130hd
export DESIGN_NAME = cpu_student_mini_physical_top_asic
export VERILOG_FILES = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.v \
  /a2/top/vortex_sp_32x1024_w4.v \
  /a2/top/vortex_sp_32x2048_w4.v \
  /a2/top/rom_block.v \
  /a2/top/student_mini_cpu_rom_bank_00.v \
  /a2/top/student_mini_cpu_rom_bank_01.v \
  /a2/top/student_mini_cpu_rom_bank_02.v \
  /a2/top/student_mini_cpu_rom_bank_03.v \
  /a2/top/student_mini_cpu_rom_bank_04.v \
  /a2/top/student_mini_cpu_rom_bank_05.v \
  /a2/top/student_mini_cpu_rom_bank_06.v \
  /a2/top/student_mini_cpu_rom_bank_07.v \
  /a2/top/student_mini_cpu_rom_bank_08.v \
  /a2/top/student_mini_cpu_rom_bank_09.v \
  /a2/top/student_mini_cpu_rom_bank_10.v \
  /a2/top/student_mini_cpu_rom_bank_11.v \
  /a2/top/student_mini_cpu_rom_bank_12.v \
  /a2/top/mapped_rom.v
export SYNTH_BLACKBOXES = sky130_sram_2kbyte_1rw1r_32x512_8
export ADDITIONAL_LEFS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.lef
export ADDITIONAL_LIBS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
export ADDITIONAL_GDS = /a2/top/sky130_sram_2kbyte_1rw1r_32x512_8.gds
export SDC_FILE = /a2/top/cpu_constraint.sdc
export DIE_AREA = 0 0 4000 3200
export CORE_AREA = 20 20 3980 3180
export PLACE_DENSITY = 0.40
export SYNTH_MEMORY_MAX_BITS = 500000
export SYNTH_MOCK_LARGE_MEMORIES = 0
export NUM_CORES = 8
export PDN_TCL = /a2/top/pdn.tcl
export MACRO_PLACE_HALO = 10 10
export POST_FINAL_REPORT_TCL = /a2/top/sdf.tcl
export GPL_TIMING_DRIVEN = 0
export MACRO_PLACEMENT_TCL = /a2/top/macro-placement.tcl
export GPL_ROUTABILITY_DRIVEN = 0
export SKIP_CTS_REPAIR_TIMING = 1
