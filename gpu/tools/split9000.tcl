read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb
set block [ord::get_db_block]
set dbu [expr {double([$block getDbUnitsPerMicron])}]
set xs {}; set ys {}
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  if {[[$inst getMaster] getType] eq "BLOCK" || [string match *fill* $m] || [string match *tap* $m] || [string match *decap* $m]} { continue }
  set b [$inst getBBox]
  lappend xs [expr {([$b xMin] + [$b xMax]) / 2.0 / $dbu}]
  lappend ys [expr {([$b yMin] + [$b yMax]) / 2.0 / $dbu}]
}
proc pick {vals frac} {
  set s [lsort -real $vals]
  return [lindex $s [expr {int($frac * ([llength $s] - 1))}]]
}
set n [llength $ys]
set ymed [pick $ys 0.5]
set xlo {}; set xhi {}
set i 0
foreach y $ys {
  if {$y < $ymed} { lappend xlo [lindex $xs $i] } else { lappend xhi [lindex $xs $i] }
  incr i
}
set xb [pick $xlo 0.5]
set xt [pick $xhi 0.5]
puts "MEDIAN_CELLS $n ymed=$ymed xb=$xb xt=$xt"
puts "SPLIT $xb $ymed $xt $ymed"
puts "MEDIAN_DONE"
