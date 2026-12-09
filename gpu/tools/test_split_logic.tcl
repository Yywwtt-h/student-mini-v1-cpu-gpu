read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb
set block [ord::get_db_block]
set dbu [$block getDbUnitsPerMicron]
set die [$block getDieArea]
set cx [expr {([$die xMin] + [$die xMax]) / 2}]
set cy [expr {([$die yMin] + [$die yMax]) / 2}]
proc quadrant {x y} { global cx cy; return [expr {($x >= $cx) + 2 * ($y >= $cy)}] }
set split {}
foreach v {3962 3400 3799 3400} { lappend split [expr {$v * $dbu}] }
proc cell_region {x y} {
  global split dbu
  if {![llength $split]} { return [quadrant $x $y] }
  lassign $split xb yl xt yr
  if {$y < $yl && $x < $xb} { return 0 }
  if {$x >= $xb && $y < $yr} { return 1 }
  if {$x < $xt} { return 2 }
  return 3
}
set c1 {0 0 0 0}; set c2 {0 0 0 0}
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  if {[[$inst getMaster] getType] eq "BLOCK" || [string match *fill* $m] || [string match *tap* $m] || [string match *decap* $m]} { continue }
  set b [$inst getBBox]
  set x [expr {([$b xMin] + [$b xMax]) / 2}]
  set y [expr {([$b yMin] + [$b yMax]) / 2}]
  lset c1 [quadrant $x $y] [expr {[lindex $c1 [quadrant $x $y]] + 1}]
  lset c2 [cell_region $x $y] [expr {[lindex $c2 [cell_region $x $y]] + 1}]
}
puts "DBU $dbu SPLIT $split"
puts "CROSS $c1"
puts "PINWHEEL $c2"
puts "TEST_DONE"
