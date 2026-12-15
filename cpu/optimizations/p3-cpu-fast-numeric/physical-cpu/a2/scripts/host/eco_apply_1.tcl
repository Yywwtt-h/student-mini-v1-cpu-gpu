set ROOT /home/ywt/cpu-resignoff/a2
set in_db $::env(ECO_IN_DB)
set in_sdc $::env(ECO_IN_SDC)
set in_spef $::env(ECO_IN_SPEF)
set out_db $::env(ECO_OUT_DB)
set net_file $::env(ECO_NET_FILE)
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
read_sdc $in_sdc
source $FLOW/platforms/sky130hd/setRC.tcl
read_spef $in_spef
set_propagated_clock [all_clocks]
set block [ord::get_db_block]
set db [$block getDb]

array set modified_nets {}
array set deleted_nets {}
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

puts "ECO_START setup=[worst_slack -max] hold=[worst_slack -min]"

# ---------------------------------------------------------------------------
# 1. Remove alternating interior wire* repeater stages on macro dout1 paths
# ---------------------------------------------------------------------------
set paths [find_timing_paths -path_delay max -slack_max 0.02 -group_path_count 500 -sort_by_slack]
puts "N_PATHS=[llength $paths]"
array set remove_targets {}
foreach p $paths {
  set sp [get_property $p startpoint]
  set spn [get_property $sp full_name]
  if {![string match {*/dout1\[*} $spn]} { continue }
  set seq {}
  foreach pt [get_property $p points] {
    set pin [get_property $pt pin]
    set pn [get_property $pin full_name]
    set idx [string last "/" $pn]
    if {$idx <= 0} continue
    set iname [string range $pn 0 [expr {$idx-1}]]
    if {[lsearch -exact $seq $iname] < 0} { lappend seq $iname }
  }
  set isbuf {}
  foreach iname $seq {
    set b 0
    if {[regexp {^wire[0-9]+$} $iname]} { set b 1 }
    lappend isbuf $b
  }
  set i 0
  set L [llength $seq]
  while {$i < $L} {
    if {[lindex $isbuf $i] == 1} {
      set j $i
      while {$j < $L && [lindex $isbuf $j] == 1} { incr j }
      set run [lrange $seq $i [expr {$j-1}]]
      if {[llength $run] >= 2} {
        for {set k 1} {$k < [llength $run]-1} {incr k 2} {
          set target [lindex $run $k]
          set remove_targets($target) 1
        }
      }
      set i $j
    } else {
      incr i
    }
  }
}
set nremoved 0
foreach target [lsort [array names remove_targets]] {
  set inst [$block findInst $target]
  if {$inst eq "NULL"} continue
  set in_it ""; set out_it ""; set in_net ""; set out_net ""
  foreach it [$inst getITerms] {
    set io [$it getIoType]
    if {$io eq "INPUT"} { set in_it $it; set in_net [$it getNet] }
    if {$io eq "OUTPUT"} { set out_it $it; set out_net [$it getNet] }
  }
  if {$in_it eq "" || $out_it eq "" || $in_net eq "NULL" || $out_net eq "NULL"} continue
  if {[is_power_net [$in_net getName]] || [is_power_net [$out_net getName]]} continue
  set sinks {}
  set ok 1
  foreach it2 [$out_net getITerms] {
    if {[$it2 getInst] eq $inst} continue
    if {[$it2 getIoType] ne "INPUT"} { set ok 0; break }
    lappend sinks $it2
  }
  set bterms [$out_net getBTerms]
  if {$bterms ne "" && [llength $bterms] > 0} { set ok 0 }
  if {!$ok || [llength $sinks] != 1} {
    puts "SKIP_BYPASS $target sinks=[llength $sinks] ok=$ok"
    continue
  }
  foreach it2 $sinks {
    $it2 disconnect
    $it2 connect $in_net
  }
  mark_net $in_net
  set oname [$out_net getName]
  set deleted_nets($oname) $out_net
  odb::dbInst_destroy $inst
  incr nremoved
  puts "BYPASS $target in=[$in_net getName] out=$oname"
}
puts "NREMOVED=$nremoved"
foreach oname [array names deleted_nets] {
  set onet $deleted_nets($oname)
  set w [$onet getWire]
  if {$w ne "NULL" && $w ne ""} {
    if {[catch {odb::dbWire_destroy $w} e]} { puts "DELNETWIRE_ERR $oname $e" }
  }
  set left_it [llength [$onet getITerms]]
  set left_bt [llength [$onet getBTerms]]
  if {$left_it == 0 && $left_bt == 0} {
    if {[catch {odb::dbNet_destroy $onet} e]} { puts "DELNET_ERR $oname $e" }
  } else {
    puts "DELNET_KEEP $oname it=$left_it bt=$left_bt"
  }
}

# ---------------------------------------------------------------------------
# 2. Targeted drive-strength upsizes on shared weak cells
# ---------------------------------------------------------------------------
foreach spec {
  {_33597_ buf_16} {_33598_ nand3b_4} {_33599_ nand3_4} {_33600_ o21ai_4}
  {fanout1722 buf_16} {fanout1721 buf_16} {_33607_ o2111a_4} {_33608_ nand2_8}
  {_33643_ clkbuf_8} {_33655_ clkbuf_16} {fanout961 buf_16} {fanout960 buf_16}
  {_50902_ nand4_4} {_50906_ a21oi_4} {_50911_ a21oi_4}
  {wire3912 buf_16} {rebuffer6837 buf_16}
  {_33657_ mux2i_4} {_33741_ and3_4} {_33743_ clkbuf_16} {_33744_ a31oi_4}
  {_33745_ nand4_4} {_33776_ nand3_4} {_33659_ o21ai_4}
  {wire1964 buf_16} {rebuffer6859 buf_16} {wire1005 buf_16}
  {_39647_ inv_16} {_39650_ a31oi_4} {_39651_ nand2b_4} {_39652_ nand3_4}
  {_42030_ inv_8} {_29865_ nor2_8} {_29866_ inv_8}
  {_39656_ clkbuf_8} {_39657_ clkbuf_16} {_39658_ a221oi_4}
  {_39681_ a221oi_4} {_39682_ a21oi_4} {_39683_ inv_16}
  {wire408 buf_8} {wire409 buf_16} {wire5238 clkbuf_8}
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

# ---------------------------------------------------------------------------
# 3. Split high-fanout ROM bank06 address nets into spatial groups
# ---------------------------------------------------------------------------
set rom06 [$block findInst u_rom.bank_06]
if {$rom06 ne "NULL"} {
  for {set bit 0} {$bit < 10} {incr bit} {
    set pinname "u_rom.bank_06/address\[$bit\]"
    set target_it ""
    foreach it [$rom06 getITerms] {
      if {[[$it getMTerm] getName] eq "address\[$bit\]"} { set target_it $it; break }
    }
    if {$target_it eq ""} { continue }
    set net [$target_it getNet]
    if {$net eq "NULL" || $net eq ""} { continue }
    set pairs {}
    foreach it [$net getITerms] {
      if {[$it getIoType] ne "INPUT"} continue
      set bb [$it getBBox]
      set xc [expr {([$bb xMin] + [$bb xMax]) / 2.0}]
      set yc [expr {([$bb yMin] + [$bb yMax]) / 2.0}]
      set ii [$it getInst]
      lappend pairs [list $xc $yc "[$ii getName]/[[$it getMTerm] getName]" $xc $yc]
    }
    set nload [llength $pairs]
    if {$nload <= 2} { continue }
    set sorted [lsort -real -index 0 $pairs]
    set ng [expr {($nload + 2) / 3}]
    set base [expr {$nload / $ng}]
    set extra [expr {$nload % $ng}]
    set idx 0
    for {set g 0} {$g < $ng} {incr g} {
      set gs [expr {$base + ($g < $extra ? 1 : 0)}]
      set group [lrange $sorted $idx [expr {$idx + $gs - 1}]]
      incr idx $gs
      if {$g == 0} continue
      set pins {}
      set sx 0.0; set sy 0.0
      foreach item $group {
        lappend pins [lindex $item 2]
        set sx [expr {$sx + [lindex $item 3]}]
        set sy [expr {$sy + [lindex $item 4]}]
      }
      set x_um [expr {$sx / [llength $group] / 1000.0}]
      set y_avg [expr {$sy / [llength $group] / 1000.0}]
      if {$y_avg < 1700.0} { set y_um 1650.0 } else { set y_um 2360.0 }
      set bname "eco_romb${bit}_$g"
      set nname "eco_romnet${bit}_$g"
      puts "ROMSPLIT bit=$bit net=[$net getName] group=$g pins=$pins loc=$x_um,$y_um"
      if {[catch {set res [insert_buffer -buffer_cell sky130_fd_sc_hd__buf_16 -net [$net getName] -load_pins $pins -location [list $x_um $y_um] -buffer_name $bname -net_name $nname]} e]} {
        puts "ROMSPLIT_ERR bit=$bit group=$g $e"
      } else {
        set rname [get_property $res name]
        puts "ROMSPLIT_OK bit=$bit group=$g inst=$rname"
        set ni [$block findInst $rname]
        if {$ni ne "NULL"} { mark_inst_nets $ni }
        mark_net $net
      }
    }
  }
} else {
  puts "NO_ROM06"
}

# ---------------------------------------------------------------------------
# 4. Legalize placement, track moved cells, and clear wires on affected nets
# ---------------------------------------------------------------------------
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
foreach nm [array names pos1] {
  if {![info exists pos0($nm)]} {
    set inst [$block findInst $nm]
    mark_inst_nets $inst
    puts "NEWCELL $nm"
  }
}
set mod_count 0
set fh [open $net_file w]
foreach nm [lsort [array names modified_nets]] {
  set net $modified_nets($nm)
  set w [$net getWire]
  if {$w ne "NULL" && $w ne ""} {
    if {[catch {odb::dbWire_destroy $w} e]} {
      puts "CLEARWIRE_ERR $nm $e"
    }
  }
  $net clearGuides
  puts $fh $nm
  incr mod_count
}
close $fh
puts "MODIFIED_NETS=$mod_count"
puts "ECO_END"
write_db $out_db
