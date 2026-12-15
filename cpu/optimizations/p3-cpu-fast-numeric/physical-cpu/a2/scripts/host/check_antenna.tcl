set ROOT /home/ywt/cpu-resignoff/a2
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set in_db $::env(CHK_DB)
set out_rpt $::env(CHK_RPT)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
set rc [check_antennas -report_file $out_rpt]
puts "CHECK_ANTENNAS_RC=$rc"
puts "DONE"
