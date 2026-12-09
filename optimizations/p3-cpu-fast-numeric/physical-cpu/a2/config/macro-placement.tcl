# A2 flat top: 15 x 2 KiB SRAM macros + 13 x ROM bank hard macros.
# Wide (300 um) routing channels below every macro row so the dense pin
# fields can escape without met1/met2 hotspots.
set block [ord::get_db_block]
set sram {}
set rom {}
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  if {$m eq "sky130_sram_2kbyte_1rw1r_32x512_8"} { lappend sram [$inst getName] }
  if {[string match "student_mini_cpu_rom_bank_*" $m]} { lappend rom [$inst getName] }
}
if {[llength $sram] != 15} { error "expected 15 SRAM macros, found [llength $sram]" }
if {[llength $rom] != 13} { error "expected 13 ROM macros, found [llength $rom]" }
set sram [lsort $sram]
set ys_s {3960.0 3244.0 2528.0}
set i 0
foreach name $sram {
  set row [expr {$i / 5}]
  set col [expr {$i % 5}]
  place_macro -macro_name $name -location [list [expr {120.0 + 733.0 * $col}] [lindex $ys_s $row]] -orientation R0
  incr i
}
set rom [lsort $rom]
set ys_r {200.0 1010.0}
set i 0
foreach name $rom {
  set row [expr {$i / 7}]
  set col [expr {$i % 7}]
  place_macro -macro_name $name -location [list [expr {120.0 + 540.0 * $col}] [lindex $ys_r $row]] -orientation R0
  incr i
}
