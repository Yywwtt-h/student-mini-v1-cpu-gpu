set ROOT /home/ywt/cpu-resignoff/a2
set in_db $::env(ECO_IN_DB)
set out_db $::env(ECO_OUT_DB)
set net_file $::env(ECO_NET_FILE)
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
set block [ord::get_db_block]
set db [$block getDb]
array set modified_nets {}
proc is_power_net {name} {
  if {[lsearch -exact {VDD VSS VPWR VGND VNB VPB} $name] >= 0} { return 1 }
  return 0
}
proc mark_net {net} {
  global modified_nets
  if {$net eq "NULL" || $net eq ""} return
  set name [$net getName]
  if {[is_power_net $name]} return
  set modified_nets($name) $net
}
proc mark_inst_nets {inst} {
  if {$inst eq "NULL"} return
  foreach it [$inst getITerms] {
    set n [$it getNet]
    if {$n ne "NULL" && $n ne ""} { mark_net $n }
  }
}
foreach spec {
  {_35637_ o21ai_4} {_35641_ nand2b_4} {_35718_ clkbuf_16}
  {_35784_ clkbuf_16} {_37367_ nand3_4} {_37371_ nand4_4}
  {_37372_ nand3_4} {wire2116 buf_16} {wire742 buf_16} {wire641 buf_16}
} {
  set name [lindex $spec 0]; set nm [lindex $spec 1]
  set inst [$block findInst $name]
  if {$inst eq "NULL"} { puts "UPSIZE_MISSING $name"; continue }
  set cur [[$inst getMaster] getName]
  if {$cur eq "sky130_fd_sc_hd__${nm}"} continue
  set newm [$db findMaster sky130_fd_sc_hd__${nm}]
  if {$newm eq "NULL"} { puts "UPSIZE_NO_MASTER $name $nm"; continue }
  mark_inst_nets $inst
  if {[catch {replace_cell $name sky130_fd_sc_hd__${nm}} e]} {
    puts "UPSIZE_FAIL $name $e"
  } else {
    puts "UPSIZED $name $cur -> sky130_fd_sc_hd__${nm}"
    mark_inst_nets $inst
  }
}
array set pos0 {}
foreach inst [$block getInsts] {
  set nm [$inst getName]
  set bb [$inst getBBox]
  set pos0($nm) "[$bb xMin],[$bb yMin],[$bb xMax],[$bb yMax],[$inst getOrient]"
}
set_placement_padding -global -left 0 -right 0
if {[catch {detailed_placement} e]} { puts "DPL_ERR $e" }
if {[catch {check_placement -verbose} e]} { puts "CHECKPLACE_NOTE $e" }
array set pos1 {}
foreach inst [$block getInsts] {
  set nm [$inst getName]
  set bb [$inst getBBox]
  set pos1($nm) "[$bb xMin],[$bb yMin],[$bb xMax],[$bb yMax],[$inst getOrient]"
}
set moved 0
foreach nm [array names pos0] {
  if {[info exists pos1($nm)] && $pos0($nm) ne $pos1($nm)} {
    incr moved
    set inst [$block findInst $nm]
    mark_inst_nets $inst
  }
}
puts "DPL_MOVED=$moved"
set mod_count 0
set fh [open $net_file w]
foreach nm [lsort [array names modified_nets]] {
  set net $modified_nets($nm)
  set w [$net getWire]
  if {$w ne "NULL" && $w ne ""} {
    if {[catch {odb::dbWire_destroy $w} e]} { puts "CLEARWIRE_ERR $nm $e" }
  }
  $net clearGuides
  puts $fh $nm
  incr mod_count
}
close $fh
puts "MODIFIED_NETS=$mod_count"
write_db $out_db
puts "ECO2_DONE"
