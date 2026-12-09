read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb
set block [ord::get_db_block]
set lines {2400 2800 3200 3600 4000 4400 4800}
array set cross {}
foreach y $lines { set cross($y) 0 }
set n 0
foreach net [$block getNets] {
  if {[$net isSpecial]} { continue }
  set sig [$net getSigType]
  if {$sig in {POWER GROUND}} { continue }
  set lo 1e18; set hi -1e18
  foreach it [$net getITerms] {
    lassign [$it getAvgXY] ok x y
    if {!$ok} { continue }
    if {$y < $lo} { set lo $y }
    if {$y > $hi} { set hi $y }
  }
  if {$lo > $hi} { continue }
  incr n
  set lo [expr {$lo / 1000.0}]; set hi [expr {$hi / 1000.0}]
  foreach y $lines {
    if {$lo < $y && $hi > $y} { incr cross($y) }
  }
}
puts "NETS $n"
foreach y $lines { puts "CROSSY $y $cross($y)" }
puts "CROSSY_DONE"
