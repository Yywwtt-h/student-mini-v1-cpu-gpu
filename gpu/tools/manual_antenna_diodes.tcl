# Targeted antenna fix: add diode_2 instances next to the two violating sinks and re-route.
# The stock repair_antennas cannot add a second diode on a net ("Unable to repair antennas on
# net with diodes") and only one diode drive exists, so net13378 (no diode) and net50211
# (one diode, still over the met3 side-area limit) are fixed by explicit extra diodes here.
read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set dbu [$block getDbUnitsPerMicron]
set dm [$db findMaster sky130_fd_sc_hd__diode_2]
set vdd [$block findNet VDD]
set vss [$block findNet VSS]

set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}

proc add_diode {block dm vdd vss net_name x y tag} {
  set net [$block findNet $net_name]
  if {$net eq "NULL"} { error "no net $net_name" }
  set inst [odb::dbInst_create $block $dm "ANTFIX_${tag}"]
  $inst setLocation $x $y
  $inst setPlacementStatus PLACED
  [$inst findITerm DIODE] connect $net
  foreach pg {VPWR VPB} { set t [$inst findITerm $pg]; if {$t ne "NULL"} { $t connect $vdd } }
  foreach pg {VGND VNB} { set t [$inst findITerm $pg]; if {$t ne "NULL"} { $t connect $vss } }
  puts "ANTFIX_ADDED $tag $net_name at $x $y"
}

# net13378: long met3 run, no diode. Sink _351619_ at (2665.70,1139.68)
add_diode $block $dm $vdd $vss net13378 [expr {int(2665.70*$dbu)}] [expr {int(1139.68*$dbu)}] 13378a
add_diode $block $dm $vdd $vss net13378 [expr {int(2675.70*$dbu)}] [expr {int(1139.68*$dbu)}] 13378b
# net50211: one diode already present, add two next to the flop sink at (3600.88,1316.48)
add_diode $block $dm $vdd $vss net50211 [expr {int(3600.88*$dbu)}] [expr {int(1316.48*$dbu)}] 50211a
add_diode $block $dm $vdd $vss net50211 [expr {int(3600.88*$dbu)}] [expr {int(1306.48*$dbu)}] 50211b

detailed_placement
check_placement -verbose
foreach i $fixed { $i setPlacementStatus PLACED }

global_route -start_incremental -allow_congestion
global_route -end_incremental -allow_congestion
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer
detailed_route -output_drc $env(STUDENT_MINI_DRC) -droute_end_iter 64 -verbose 1
set after [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "STUDENT_MINI_ANTENNA_AFTER $after"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX_DONE"
