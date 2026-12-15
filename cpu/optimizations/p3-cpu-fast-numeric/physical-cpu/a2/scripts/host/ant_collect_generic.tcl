set ROOT /home/ywt/cpu-resignoff/a2
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set in_db $::env(ANT_IN_DB)
set changed_file $::env(ANT_CHANGED)
set out_nets $::env(ANT_OUT_NETS)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
set block [ord::get_db_block]
array set target_insts {}
set fh [open $changed_file r]
while {[gets $fh line] >= 0} { if {$line ne ""} { set target_insts($line) 1 } }
close $fh
array set nets {}
foreach inst [$block getInsts] {
  set nm [$inst getName]
  set take 0
  if {[info exists target_insts($nm)]} { set take 1 }
  if {$take} {
    foreach it [$inst getITerms] {
      if {[$it getIoType] eq "INPUT"} {
        set net [$it getNet]
        if {$net ne "NULL" && $net ne ""} { set nets([$net getName]) 1 }
      }
    }
  }
}
puts "TOTAL_NETS=[array size nets]"
set fh [open $out_nets w]
foreach nm [lsort [array names nets]] { puts $fh $nm }
close $fh
puts DONE
