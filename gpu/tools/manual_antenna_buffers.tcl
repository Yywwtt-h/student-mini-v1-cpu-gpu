# Targeted antenna fix: one buffer at the driver-sink midpoint of each violating net.
# A 1.5 mm met3 run (net13378) and a 0.56 mm met3 run (net50211) are split in two, so each gate sees
# half the met3 side area.  Only the new buffers are legalized; the existing route is kept and the
# two changed nets are re-routed.
read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set dbu [$block getDbUnitsPerMicron]
set bm [$db findMaster sky130_fd_sc_hd__buf_4]
set vdd [$block findNet VDD]
set vss [$block findNet VSS]

set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}

set tag [clock seconds]
set k 0
proc midpoint_buffer {block db dbu bm vdd vss net_name tag k} {
  set net [$block findNet $net_name]
  if {$net eq "NULL"} { error "no net $net_name" }
  set drv ""
  set sink ""
  foreach it [$net getITerms] {
    if {[$it isOutputSignal]} { set drv $it; continue }
    if {[[$it getMTerm] getName] eq "DIODE"} { continue }
    if {$sink eq ""} { set sink $it }
  }
  if {$drv eq "" || $sink eq ""} { puts "MIDBUF_SKIP $net_name drv=$drv sink=$sink"; return 0 }
  lassign [[$drv getInst] getLocation] dx dy
  lassign [[$sink getInst] getLocation] sx sy
  set mx [expr {round(($dx + $sx) / 2.0)}]
  set my [expr {round(($dy + $sy) / 2.0)}]
  set b [odb::dbInst_create $block $bm "antmid_${tag}_${k}"]
  set nnet [odb::dbNet_create $block "antmid_net_${tag}_${k}"]
  $sink disconnect
  $sink connect $nnet
  [$b findITerm X] connect $nnet
  [$b findITerm A] connect $net
  foreach pg {VPWR VPB} { set t [$b findITerm $pg]; if {$t ne "NULL"} { $t connect $vdd } }
  foreach pg {VGND VNB} { set t [$b findITerm $pg]; if {$t ne "NULL"} { $t connect $vss } }
  $b setLocation $mx $my
  $b setPlacementStatus PLACED
  foreach nn [list $net $nnet] {
    set w [$nn getWire]
    if {$w ne "NULL"} { odb::dbWire_destroy $w }
  }
  puts "MIDBUF $net_name drv=[$drv getInst] sink=[$sink getInst] buf=antmid_${tag}_${k} at $mx $my"
  return 1
}

set a [midpoint_buffer $block $db $dbu $bm $vdd $vss net13378 $tag $k]
set k [expr {$k + $a}]
set a [midpoint_buffer $block $db $dbu $bm $vdd $vss net50211 $tag $k]
set k [expr {$k + $a}]
puts "MIDBUF_COUNT $k"

detailed_placement
check_placement -verbose
foreach i $fixed { $i setPlacementStatus PLACED }

set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer
global_route -start_incremental -allow_congestion
global_route -end_incremental -allow_congestion
detailed_route -output_drc $env(STUDENT_MINI_DRC) -droute_end_iter 64 -verbose 1
set after [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "STUDENT_MINI_ANTENNA_AFTER $after"
write_db $env(STUDENT_MINI_OUT)
puts "MIDBUF_DONE"
