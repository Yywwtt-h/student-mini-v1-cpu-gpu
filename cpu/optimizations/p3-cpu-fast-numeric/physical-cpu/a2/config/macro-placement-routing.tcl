# A2 flat top: 15 x 2 KiB SRAM macros + 13 x ROM bank hard macros.
# Wide channels below each macro row; data_mem_quad3 is moved to the top row
# under the top-edge DFI pin field because its read data feeds dfi_p0_wrdata.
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
# swap data_mem_quad3 with the IBus-tags macro so it lands at row 0, col 2
set i_tags [lsearch -glob $sram {*IBusCachedPlugin_cache.ways_0_tags*}]
set i_q3 [lsearch -glob $sram {*data_mem_quad3*}]
if {$i_tags >= 0 && $i_q3 >= 0 && $i_tags != $i_q3} {
  set t [lindex $sram $i_tags]
  lset sram $i_tags [lindex $sram $i_q3]
  lset sram $i_q3 $t
}
set ys_s {4300.0 3400.0 2500.0}
set i 0
foreach name $sram {
  set row [expr {$i / 5}]
  set col [expr {$i % 5}]
  place_macro -macro_name $name -location [list [expr {120.0 + 783.0 * $col}] [lindex $ys_s $row]] -orientation R0
  incr i
}
set rom [lsort $rom]
set ys_r {1000.0 1610.0}
set i 0
foreach name $rom {
  set row [expr {$i / 7}]
  set col [expr {$i % 7}]
  place_macro -macro_name $name -location [list [expr {120.0 + 540.0 * $col}] [lindex $ys_r $row]] -orientation R0
  incr i
}
