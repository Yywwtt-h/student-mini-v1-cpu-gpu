set ROOT /home/ywt/cpu-resignoff/a2
set IN_DB $ROOT/backup_final/5_2_route.odb
set OUT_DB $ROOT/eco_wrapper_pre_route.odb
set NET_FILE $ROOT/eco_wrapper_nets.txt
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow

read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $IN_DB
set block [ord::get_db_block]
set db [$block getDb]
set SITE_W 460
set CELL_H 2720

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
proc get_pin {inst pin} {
  foreach it [$inst getITerms] {
    if {[[$it getMTerm] getName] eq $pin} { return $it }
  }
  return ""
}
proc move_pin_to_net {inst pin newnet} {
  set it [get_pin $inst $pin]
  if {$it eq ""} { error "pin $pin not found on [$inst getName]" }
  set old [$it getNet]
  if {$old ne "NULL" && $old ne ""} { mark_net $old }
  catch {$it disconnect}
  $it connect $newnet
  mark_net $newnet
  if {$old ne "NULL" && $old ne ""} { return [$old getName] }
  return ""
}
proc connect_new_pin {inst pin net} {
  set it [get_pin $inst $pin]
  if {$it eq ""} { error "pin $pin not found on [$inst getName]" }
  $it connect $net
  mark_net $net
}
proc connect_pg {inst} {
  global block
  set vdd [$block findNet VDD]
  set vss [$block findNet VSS]
  foreach it [$inst getITerms] {
    set pn [[$it getMTerm] getName]
    if {$pn eq "VPWR" || $pn eq "VPB"} {
      if {$vdd ne "NULL"} { catch {$it connect $vdd} }
    } elseif {$pn eq "VGND" || $pn eq "VNB"} {
      if {$vss ne "NULL"} { catch {$it connect $vss} }
    }
  }
}
proc find_free_site {block xhint yhint cell_w cell_h} {
  global SITE_W
  # exact row y = yhint; scan obstacles overlapping row band
  set intervals {}
  foreach inst [$block getInsts] {
    set bb [$inst getBBox]
    set y0 [$bb yMin]
    set y1 [$bb yMax]
    if {$y1 <= $yhint || $y0 >= $yhint + $cell_h} continue
    set x0 [$bb xMin]
    set x1 [$bb xMax]
    if {$x1 <= $x0} continue
    lappend intervals [list $x0 $x1]
  }
  set intervals [lsort -integer -index 0 $intervals]
  set core_x0 20000
  set core_x1 5580000
  set best_x ""
  set best_dist 1e30
  set cursor $core_x0
  foreach iv $intervals {
    set s [lindex $iv 0]
    set e [lindex $iv 1]
    if {$s > $cursor} {
      set gs $cursor
      set ge $s
      set ax [expr {int(ceil(double($gs)/$SITE_W))*$SITE_W}]
      if {$ax + $cell_w <= $ge} {
        set gmax [expr {$ge - $cell_w}]
        set want [expr {$xhint - $cell_w/2}]
        if {$want < $ax} { set cx $ax } elseif {$want > $gmax} { set cx [expr {int(floor(double($gmax)/$SITE_W))*$SITE_W}] } else { set cx [expr {int(round($want/$SITE_W))*$SITE_W}] }
        if {$cx < $ax} { set cx $ax }
        if {$cx > $gmax} { set cx [expr {int(floor(double($gmax)/$SITE_W))*$SITE_W}] }
        if {$cx + $cell_w <= $ge} {
          set d [expr {abs($cx - $want)}]
          if {$d < $best_dist} { set best_dist $d; set best_x $cx }
        }
      }
    }
    if {$e > $cursor} { set cursor $e }
  }
  # tail gap
  set gs $cursor
  set ge $core_x1
  if {$gs < $ge} {
    set ax [expr {int(ceil(double($gs)/$SITE_W))*$SITE_W}]
    if {$ax + $cell_w <= $ge} {
      set gmax [expr {$ge - $cell_w}]
      set want [expr {$xhint - $cell_w/2}]
      if {$want < $ax} { set cx $ax } elseif {$want > $gmax} { set cx [expr {int(floor(double($gmax)/$SITE_W))*$SITE_W}] } else { set cx [expr {int(round($want/$SITE_W))*$SITE_W}] }
      if {$cx < $ax} { set cx $ax }
      if {$cx > $gmax} { set cx [expr {int(floor(double($gmax)/$SITE_W))*$SITE_W}] }
      if {$cx + $cell_w <= $ge} {
        set d [expr {abs($cx - $want)}]
        if {$d < $best_dist} { set best_dist $d; set best_x $cx }
      }
    }
  }
  if {$best_x eq ""} { error "no free site in row $yhint near $xhint for w=$cell_w" }
  return [list $best_x $yhint]
}
proc cleanup_dead_cone {netname} {
  global block modified_nets
  set net [$block findNet $netname]
  if {$net eq "NULL"} return
  set guard 0
  while {$guard < 50} {
    incr guard
    if {$net eq "NULL"} break
    set bts [$net getBTerms]
    if {[llength $bts] > 0} break
    set its [$net getITerms]
    set drivers {}
    set sinks {}
    foreach it $its {
      if {[$it getIoType] eq "OUTPUT"} { lappend drivers $it } else { lappend sinks $it }
    }
    if {[llength $sinks] > 0} break
    if {[llength $drivers] != 1} break
    set dit [lindex $drivers 0]
    set dinst [$dit getInst]
    set diname [$dinst getName]
    set dmaster [[$dinst getMaster] getName]
    if {![string match "sky130_fd_sc_hd__*" $dmaster]} break
    if {[string match "*df*" $dmaster] || [string match "*sram*" $dmaster] || [string match "*rom*" $dmaster] || [string match "*conb*" $dmaster] || [string match "*diode*" $dmaster]} break
    puts "CLEAN_DRIVER $netname <- $diname ($dmaster)"
    set in_nets {}
    foreach it [$dinst getITerms] {
      set n [$it getNet]
      if {$it eq $dit} continue
      if {$n ne "NULL" && $n ne "" && ![is_power_net [$n getName]]} { lappend in_nets $n }
    }
    set w [$net getWire]
    if {$w ne "NULL" && $w ne ""} { catch {odb::dbWire_destroy $w} }
    catch {$net clearGuides}
    foreach it [$dinst getITerms] {
      set n [$it getNet]
      if {$n ne "NULL" && $n ne ""} { catch {$it disconnect} }
    }
    if {[catch {odb::dbNet_destroy $net} e]} { puts "CLEAN_NET_ERR $netname $e" }
    if {[info exists modified_nets($netname)]} { catch {unset modified_nets($netname)} }
    if {[catch {odb::dbInst_destroy $dinst} e]} { puts "CLEAN_INST_ERR $diname $e" }
    # find an input net that has become drainless (only driver output)
    set next ""
    foreach n $in_nets {
      if {$n eq "NULL"} continue
      set nname [$n getName]
      if {[is_power_net $nname]} continue
      set has_sink 0
      foreach it [$n getITerms] {
        if {[$it getIoType] ne "OUTPUT"} { set has_sink 1; break }
      }
      if {!$has_sink} { set next $nname; break }
    }
    if {$next eq ""} break
    set net [$block findNet $next]
    set netname $next
  }
}

puts "ECO_START setup=[worst_slack -max] hold=[worst_slack -min]"

# create nets
proc new_net {block name} {
  set n [$block findNet $name]
  if {$n ne "NULL"} { error "net $name already exists" }
  set n [odb::dbNet_create $block $name]
  return $n
}
set net_sram_csb1 [new_net $block eco_sram_csb1]
set net_ib_sel_d  [new_net $block eco_ib_sel_d]
set net_dc_sel_d  [new_net $block eco_dc_sel_d]
mark_net $net_sram_csb1
mark_net $net_ib_sel_d
mark_net $net_dc_sel_d

# target nets existing
set net_ib_csb1_en [$block findNet _06542_]
set net_dc_csb1_en [$block findNet net1425]
if {$net_ib_csb1_en eq "NULL"} { error "_06542_ missing" }
if {$net_dc_csb1_en eq "NULL"} { error "net1425 missing" }

# --- 1. retarget SRAM csb1 pins
set ib_bank0 [$block findInst {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.bank0}]
set ib_bank1 [$block findInst {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.bank1}]
set dc_bank0 [$block findInst {VexRiscv.dataCache_1.ways_0_data_merged.0.0.bank0}]
set dc_bank1 [$block findInst {VexRiscv.dataCache_1.ways_0_data_merged.0.0.bank1}]
foreach inst [list $ib_bank0 $ib_bank1] {
  set old [move_pin_to_net $inst csb1 $net_ib_csb1_en]
  puts "RETARGET IB [list $inst getName] csb1 old=$old new=_06542_"
}
foreach inst [list $dc_bank0 $dc_bank1] {
  set old [move_pin_to_net $inst csb1 $net_dc_csb1_en]
  puts "RETARGET DC [$inst getName] csb1 old=$old new=net1425"
}
set sram_banks {}
foreach b {0 1 2 3} {
  set inst [$block findInst sram.0.0.bank$b]
  if {$inst eq "NULL"} { error "sram bank$b missing" }
  lappend sram_banks $inst
  set old [move_pin_to_net $inst csb1 $net_sram_csb1]
  puts "RETARGET SRAM bank$b csb1 old=$old new=eco_sram_csb1"
}

# --- 2. cleanup old csb1 driver cones
foreach oldnet {net652 _06540_ _06545_ net1130 net1769 _04150_ net1726 net2003} {
  cleanup_dead_cone $oldnet
}

# --- 3. sel_r enable muxes
set master_mux [$db findMaster sky130_fd_sc_hd__mux2_1]
if {$master_mux eq "NULL"} { error "mux2_1 master missing" }
proc add_mux_before_dff {inst_name mux_name net_name re_net src_net_name} {
  global block db modified_nets master_mux SITE_W CELL_H
  set dff [$block findInst $inst_name]
  if {$dff eq "NULL"} { error "dff $inst_name missing" }
  set dit [get_pin $dff D]
  set qit [get_pin $dff Q]
  set dnet [$dit getNet]
  set qnet [$qit getNet]
  mark_net $dnet
  mark_net $qnet
  mark_net $re_net
  set bb [$dff getBBox]
  set xhint [expr {[$bb xMin]}]
  set yhint [expr {[$bb yMin]}]
  set site [find_free_site $block $xhint $yhint 4140 $CELL_H]
  set sx [lindex $site 0]
  set sy [lindex $site 1]
  if {[catch {set mux [odb::dbInst_create $block $master_mux $mux_name]} e]} { error "create mux $mux_name: $e" }
  $mux setOrient R0
  $mux setLocation $sx $sy
  $mux setPlacementStatus PLACED
  connect_pg $mux
  $dit disconnect
  $dit connect $net_name
  connect_new_pin $mux A0 $qnet
  connect_new_pin $mux A1 $dnet
  connect_new_pin $mux S $re_net
  connect_new_pin $mux X $net_name
  mark_inst_nets $mux
  mark_net $net_name
  puts "ADD_MUX $mux_name at $sx,$sy D=$dnet Q=$qnet S=$re_net X=$net_name"
}
set ib_dff {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.sel_r$_DFF_P_}
set dc_dff {VexRiscv.dataCache_1.ways_0_data_merged.0.0.sel_r$_DFF_P_}
set ib_re [$block findNet {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.read_enable}]
set dc_re [$block findNet {VexRiscv.dataCache_1._zz_ways_0_dataReadRspMem}]
if {$ib_re eq "NULL"} { error "IBus read_enable net missing" }
if {$dc_re eq "NULL"} { error "Dcache read_enable net missing" }
# note proc passes net objects via global variable names? using array trick simpler inline calls
proc connect_mux_to_dff {dffname muxname xnet renet} {
  global block modified_nets master_mux CELL_H
  set dff [$block findInst $dffname]
  if {$dff eq "NULL"} { error "dff $dffname missing" }
  set dit [get_pin $dff D]
  set qit [get_pin $dff Q]
  set dnet [$dit getNet]
  set qnet [$qit getNet]
  mark_net $dnet
  mark_net $qnet
  mark_net $renet
  set bb [$dff getBBox]
  set xhint [expr {[$bb xMin]}]
  set yhint [expr {[$bb yMin]}]
  set site [find_free_site $block $xhint $yhint 4140 $CELL_H]
  set sx [lindex $site 0]
  set sy [lindex $site 1]
  if {[catch {set mux [odb::dbInst_create $block $master_mux $muxname]} e]} { error "create mux $muxname: $e" }
  $mux setOrient R0
  $mux setLocation $sx $sy
  $mux setPlacementStatus PLACED
  connect_pg $mux
  $dit disconnect
  $dit connect $xnet
  connect_new_pin $mux A0 $qnet
  connect_new_pin $mux A1 $dnet
  connect_new_pin $mux S $renet
  connect_new_pin $mux X $xnet
  mark_inst_nets $mux
  mark_net $xnet
  puts "ADD_MUX $muxname at $sx,$sy D=[$dnet getName] Q=[$qnet getName] S=[$renet getName] X=[$xnet getName]"
}
connect_mux_to_dff $ib_dff eco_ib_sel_mux $net_ib_sel_d $ib_re
connect_mux_to_dff $dc_dff eco_dc_sel_mux $net_dc_sel_d $dc_re

# --- 4. constant tie for sram csb1
set master_conb [$db findMaster sky130_fd_sc_hd__conb_1]
if {$master_conb eq "NULL"} { error "conb_1 master missing" }
set site [find_free_site $block 1600000 2932160 1380 $CELL_H]
set sx [lindex $site 0]
set sy [lindex $site 1]
if {[catch {set tie [odb::dbInst_create $block $master_conb eco_sram_csb1_tie]} e]} { error "create conb: $e" }
$tie setOrient R0
$tie setLocation $sx $sy
$tie setPlacementStatus PLACED
connect_pg $tie
connect_new_pin $tie LO $net_sram_csb1
mark_net $net_sram_csb1
puts "ADD_TIE eco_sram_csb1_tie at $sx,$sy LO=eco_sram_csb1"

# mark only the nets that actually changed (not every pin of touched macros)
mark_net $net_ib_csb1_en
mark_net $net_dc_csb1_en
mark_net $net_sram_csb1
mark_net $net_ib_sel_d
mark_net $net_dc_sel_d

# capture positions before DPL
array set pos0 {}
foreach inst [$block getInsts] {
  set nm [$inst getName]
  set bb [$inst getBBox]
  set pos0($nm) "[$bb xMin],[$bb yMin],[$bb xMax],[$bb yMax],[$inst getOrient]"
}
set_placement_padding -global -left 0 -right 0
if {[catch {detailed_placement} e]} { puts "DPL_ERR $e" }
if {[catch {check_placement -verbose} e]} { puts "CHECKPLACE_NOTE $e" }
set moved 0
foreach inst [$block getInsts] {
  set nm [$inst getName]
  set bb [$inst getBBox]
  set now "[$bb xMin],[$bb yMin],[$bb xMax],[$bb yMax],[$inst getOrient]"
  if {[info exists pos0($nm)] && $pos0($nm) ne $now} {
    incr moved
    mark_inst_nets $inst
  }
}
puts "DPL_MOVED=$moved"

# destroy wires/guides of modified nets and write net list
set fh [open $NET_FILE w]
set mod_count 0
foreach nm [lsort [array names modified_nets]] {
  set net $modified_nets($nm)
  if {$net eq "NULL" || $net eq ""} continue
  if {[catch {$net getName} realname]} continue
  if {[is_power_net $realname]} continue
  set w [$net getWire]
  if {$w ne "NULL" && $w ne ""} {
    if {[catch {odb::dbWire_destroy $w} e]} { puts "CLEARWIRE_ERR $realname $e" }
  }
  catch {$net clearGuides}
  puts $fh $realname
  incr mod_count
}
close $fh
puts "MODIFIED_NETS=$mod_count"
write_db $OUT_DB
puts "ECO_WRAPPER_DONE"
