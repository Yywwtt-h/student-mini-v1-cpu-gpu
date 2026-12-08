export PLATFORM = sky130hd
export DESIGN_NAME = cpu_student_mini_physical_top_asic
export VERILOG_FILES = /a2/top/sky130_sram_1rw1r_128x256_8.v \
  /a2/top/student_mini_cpu_sram_32x1024.sv \
  /a2/top/student_mini_cpu_sram_32x2048.sv \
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
export SYNTH_BLACKBOXES = sky130_sram_1rw1r_128x256_8
export ADDITIONAL_LEFS = /a2/macros/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.lef
export ADDITIONAL_LIBS = /a2/macros/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib
export ADDITIONAL_GDS = /a2/macros/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.gds
export SDC_FILE = /a2/top/cpu_constraint.sdc
export DIE_AREA = 0 0 5200 4200
export CORE_AREA = 20 20 5180 4180
export PLACE_DENSITY = 0.35
export SYNTH_MEMORY_MAX_BITS = 500000
export SYNTH_MOCK_LARGE_MEMORIES = 0
export NUM_CORES = 8
export PDN_TCL = /a2/top/pdn_128.tcl
export MACRO_PLACE_HALO = 20 20
export GPL_TIMING_DRIVEN = 0
export GPL_ROUTABILITY_DRIVEN = 0
export SKIP_CTS_REPAIR_TIMING = 1
export POST_FINAL_REPORT_TCL = /a2/top/sdf.tcl
export MACRO_PLACEMENT_TCL = /a2/top/macro-placement-macro.tcl
