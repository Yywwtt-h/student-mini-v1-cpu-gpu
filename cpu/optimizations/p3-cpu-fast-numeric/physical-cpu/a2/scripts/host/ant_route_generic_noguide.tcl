set ROOT /home/ywt/cpu-resignoff/a2
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set in_db $::env(ANT_IN_DB)
set nets_file $::env(ANT_NETS)
set out_db $::env(ANT_OUT_DB)
set prefix $::env(ANT_PREFIX)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
read_sdc $ROOT/backup_base2/6_final.sdc
set block [ord::get_db_block]
set fh [open $nets_file r]
set nets {}
while {[gets $fh line] >= 0} {
  if {$line ne ""} {
    set nm [string map [list {\[} {[} {\]} {]}] $line]
    set net [$block findNet $line]
    if {$net ne "NULL"} {
      set w [$net getWire]
      if {$w ne "NULL" && $w ne ""} { odb::dbWire_destroy $w }
      $net clearGuides
    } else {
      puts "NET_NOT_FOUND $line"
    }
    lappend nets $nm
  }
}
close $fh
puts "N_ROUTE_NETS=[llength $nets]"
if {[catch {set_nets_to_route $nets} e]} { puts "SET_NETS_ERR $e" }
if {[catch {detailed_route -output_drc ${prefix}_drc.rpt -droute_end_iter 64 -verbose 1} e]} {
  puts "DRT_ERR $e"
} else {
  puts "DRT_OK"
}
puts "ANT_RC=[check_antennas -report_file ${prefix}_ant.rpt]"
write_db $out_db
puts "ROUND_ROUTE_DONE"
