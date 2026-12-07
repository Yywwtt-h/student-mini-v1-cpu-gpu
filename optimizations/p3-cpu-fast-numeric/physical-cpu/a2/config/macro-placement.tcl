# A2 deterministic macro placement: 15 SRAM banks in three rows of five.
# The grid leaves >=70 um channels between macros and >=150 um to the core
# edges, so the sky130hd met4/met5 PDN channels can always escape.
set expected {
  VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.u_bank0
  VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.u_bank1
  VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage.u_bank0
  VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.u_bank0
  VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.u_bank1
  VexRiscv.dataCache_1.ways_0_tags.0.0.storage.u_bank0
  data_mem_quad0.0.0.storage.u_bank0
  data_mem_quad1.0.0.storage.u_bank0
  data_mem_quad2.0.0.storage.u_bank0
  data_mem_quad3.0.0.storage.u_bank0
  sram.0.0.storage.u_bank0
  sram.0.0.storage.u_bank1
  sram.0.0.storage.u_bank2
  sram.0.0.storage.u_bank3
  tag_mem.0.0.storage.u_bank0
}
set found {}
foreach inst [[ord::get_db_block] getInsts] {
  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }
}
if {[llength $found] != [llength $expected]} {
  error "macro count differs: [llength $found] vs [llength $expected]"
}
set x0 150.0
set y0 150.0
set dx 760.0
set dy 550.0
set i 0
foreach name $expected {
  set row [expr {$i / 5}]
  set col [expr {$i % 5}]
  place_macro -macro_name $name -location [list [expr {$x0 + $col * $dx}] [expr {$y0 + $row * $dy}]] -orientation R0
  incr i
}
