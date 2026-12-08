# A2 macro placement: 11 OpenRAM 32x1024 macros in three rows (4/4/3).
# Macro is 1069.65 x 670.035 um; die 5200 x 4200 um, core 20..5180 x 20..4180.
set expected {
  VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage
  VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage
  VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage
  VexRiscv.dataCache_1.ways_0_tags.0.0.storage
  data_mem_quad0.0.0.storage
  data_mem_quad1.0.0.storage
  data_mem_quad2.0.0.storage
  data_mem_quad3.0.0.storage
  sram.0.0.storage_bank0.storage
  sram.0.0.storage_bank1.storage
  tag_mem.0.0.storage
}
set found {}
foreach inst [[ord::get_db_block] getInsts] {
  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }
}
if {[llength $found] != [llength $expected]} {
  error "macro count differs: [llength $found] vs [llength $expected]"
}
set xs {120.0 1300.0 2480.0 3660.0}
set ys {120.0 900.0 1680.0}
set i 0
foreach name $expected {
  set row [expr {$i / 4}]
  set col [expr {$i % 4}]
  place_macro -macro_name $name -location [list [lindex $xs $col] [lindex $ys $row]] -orientation R0
  incr i
}
