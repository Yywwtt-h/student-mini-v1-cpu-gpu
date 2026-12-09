read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb
set block [ord::get_db_block]
set dbu [expr {double([$block getDbUnitsPerMicron])}]
set ys {}
set xs {}
foreach inst [$block getInsts] {
  if {[[$inst getMaster] getType] eq "BLOCK"} { continue }
  set b [$inst getBBox]
  lappend xs [expr {([$b xMin] + [$b xMax]) / 2.0 / $dbu}]
  lappend ys [expr {([$b yMin] + [$b yMax]) / 2.0 / $dbu}]
}
proc pct {vals p} {
  set s [lsort -real $vals]
  return [lindex $s [expr {int(($p / 100.0) * ([llength $s] - 1))}]]
}
puts "CELLS [llength $ys]"
foreach p {10 20 25 30 35 40 45 50 55 60 65 70 75 80 90} {
  puts "YPCT $p [pct $ys $p]"
}
foreach p {10 25 40 50 60 75 90} {
  puts "XPCT $p [pct $xs $p]"
}
# x medians of the bottom and top halves at a few horizontal lines
foreach y0 {2400 2600 2800 3000 3200 3400 3700} {
  set lo {}; set hi {}
  set i 0
  foreach y $ys {
    if {$y < $y0} { lappend lo [lindex $xs $i] } else { lappend hi [lindex $xs $i] }
    incr i
  }
  puts "SPLIT y=$y0 below=[llength $lo] above=[llength $hi] xlo=[pct $lo 50] xhi=[pct $hi 50]"
}
puts "HIST_DONE"
