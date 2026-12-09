read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb
set block [ord::get_db_block]
set dbu [expr {double([$block getDbUnitsPerMicron])}]
set ys {}
set xs {}
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  if {[[$inst getMaster] getType] eq "BLOCK" || [string match *fill* $m] || [string match *tap* $m] || [string match *decap* $m]} { continue }
  set b [$inst getBBox]
  lappend xs [expr {([$b xMin] + [$b xMax]) / 2.0 / $dbu}]
  lappend ys [expr {([$b yMin] + [$b yMax]) / 2.0 / $dbu}]
}
proc pct {vals p} {
  set s [lsort -real $vals]
  return [lindex $s [expr {int(($p / 100.0) * ([llength $s] - 1))}]]
}
puts "CELLS [llength $ys]"
foreach y0 {2200 2400 2600 2800 3000 3200 3400 3600} {
  set lo {}; set hi {}
  set i 0
  foreach y $ys {
    if {$y < $y0} { lappend lo [lindex $xs $i] } else { lappend hi [lindex $xs $i] }
    incr i
  }
  puts "SPLIT y=$y0 below=[llength $lo] above=[llength $hi] xlo=[pct $lo 50] xhi=[pct $hi 50]"
}
puts "HIST_DONE"
