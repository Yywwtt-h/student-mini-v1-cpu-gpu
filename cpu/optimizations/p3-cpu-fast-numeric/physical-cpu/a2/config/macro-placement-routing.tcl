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
# Put all four data_mem_quad macros in the top SRAM row (row 0) directly under
# the top-edge DFI pin field; their read data feeds dfi_p0_wrdata.  One other
# macro takes the remaining row-0 slot (col 0); quads occupy cols 1..4.
set quads [lsort [lsearch -all -inline $sram {*data_mem_quad*}]]
set others [lsort [lsearch -all -inline -not $sram {*data_mem_quad*}]]
if {[llength $quads] != 4} { error "expected 4 data_mem_quad macros, found [llength $quads]" }
set sram [list [lindex $others 0]]
foreach q $quads { lappend sram $q }
foreach o [lrange $others 1 end] { lappend sram $o }
puts "A2_SRAM_ORDER [join $sram { }]"
set ys_s {4300.0 3400.0 2500.0}
set i 0
foreach name $sram {
  set row [expr {$i / 5}]
  set col [expr {$i % 5}]
  place_macro -macro_name $name -location [list [expr {120.0 + 783.0 * $col}] [lindex $ys_s $row]] -orientation R0
  incr i
}
set rom [lsort $rom]
# Wider ROM channels: 220 um between banks in a row (pitch 720 um) and 280 um
# between the two ROM rows, so the scattered boundary pins on all four ROM
# macro edges have open legal cell sites next to them and can be buffered.
set ys_r {1000.0 1780.0}
set i 0
foreach name $rom {
  set row [expr {$i / 7}]
  set col [expr {$i % 7}]
  place_macro -macro_name $name -location [list [expr {120.0 + 720.0 * $col}] [lindex $ys_r $row]] -orientation R0
  incr i
}

# Hard placement blockages in the narrow vertical slits between horizontally
# adjacent SRAM macros.  Standard cells trapped in these pin-escape canyons
# caused >90% of the detailed-route shorts even though global routing had zero
# overflow; keep the slits open for routing only.
set all_boxes {}
foreach name [concat $sram $rom] {
  set inst [$block findInst $name]
  if {$inst eq "NULL"} { error "cannot find macro instance $name" }
  set box [$inst getBBox]
  lappend all_boxes [list $name [$box xMin] [$box yMin] [$box xMax] [$box yMax]]
}
set nblk 0
# Narrow vertical slits between horizontally adjacent macros in the same row
# (SRAM 100 um gaps and ROM 40 um gaps).
foreach a $all_boxes {
  foreach b $all_boxes {
    lassign $a an ax0 ay0 ax1 ay1
    lassign $b bn bx0 by0 bx1 by1
    if {$an eq $bn} { continue }
    if {abs($ay0 - $by0) > 1000} { continue }
    if {$bx0 > $ax1} {
      set gap [expr {$bx0 - $ax1}]
      if {$gap < 150000} {
        odb::dbBlockage_create $block $ax1 [expr {max($ay0, $by0)}] $bx0 [expr {min($ay1, $by1)}]
        incr nblk
      }
    }
  }
}
# Narrow horizontal corridors between adjacent macro rows (ROM rows are
# 110 um apart; SRAM rows are ~483 um apart and stay open).
array set rowMinX {}
array set rowMaxX {}
array set rowMinY {}
array set rowMaxY {}
foreach bx $all_boxes {
  lassign $bx bn x0 y0 x1 y1
  set key [expr {int(round($y0 / 1000.0))}]
  if {![info exists rowMinX($key)]} {
    set rowMinX($key) $x0; set rowMaxX($key) $x1
    set rowMinY($key) $y0; set rowMaxY($key) $y1
  } else {
    if {$x0 < $rowMinX($key)} { set rowMinX($key) $x0 }
    if {$x1 > $rowMaxX($key)} { set rowMaxX($key) $x1 }
    if {$y0 < $rowMinY($key)} { set rowMinY($key) $y0 }
    if {$y1 > $rowMaxY($key)} { set rowMaxY($key) $y1 }
  }
}
set keys [lsort -integer [array names rowMinX]]
set ncorr 0
for {set k 0} {$k < [llength $keys] - 1} {incr k} {
  set ka [lindex $keys $k]
  set kb [lindex $keys [expr {$k + 1}]]
  set gap [expr {$rowMinY($kb) - $rowMaxY($ka)}]
  if {$gap > 0 && $gap < 150000} {
    set x0 [expr {min($rowMinX($ka), $rowMinX($kb))}]
    set x1 [expr {max($rowMaxX($ka), $rowMaxX($kb))}]
    odb::dbBlockage_create $block $x0 $rowMaxY($ka) $x1 $rowMinY($kb)
    incr ncorr
  }
}
puts "A2_MACRO_BLOCKAGES slits=$nblk corridors=$ncorr"
