set ROOT /home/ywt/cpu-resignoff/a2
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set in_db $::env(ANT_IN_DB)
set out_db $::env(ANT_OUT_DB)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
read_sdc $ROOT/backup_base2/6_final.sdc
set_propagated_clock [all_clocks]
puts "ANT0=[check_antennas]"
if {[catch {set res [repair_antennas sky130_fd_sc_hd__diode_2 -iterations 5]} e]} {
  puts "REPAIR_ERR $e"
} else {
  puts "REPAIR_RES $res"
}
puts "ANT1=[check_antennas]"
write_db $out_db
puts "REPAIR_DONE"
