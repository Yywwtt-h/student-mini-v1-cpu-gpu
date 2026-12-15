# Insert a strong buffer adjacent to every SRAM/ROM macro output pin so the
# weak macro driver only sees a very short net.  Output pins kept in a list
# with their target location; detailed_placement then legalizes the new cells.
set ROOT /home/ywt/cpu-resignoff/a2
set in_db $::env(INS_IN)
set out_db $::env(INS_OUT)
set logdb $::env(INS_LOG)
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
set block [ord::get_db_block]
set buf_cell sky130_fd_sc_hd__buf_12
set buf_w 7.36
set buf_h 2.72
set n 0
set logf [open $logdb w]
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  set is_sram [string match "sky130_sram_2kbyte_1rw1r_32x512_8" $m]
  set is_rom [string match "student_mini_cpu_rom_bank_*" $m]
  if {!$is_sram && !$is_rom} { continue }
  set iname [$inst getName]
  # data_mem_quad macros feed the top-level DFI write-data outputs through a
  # short local mux; their routed output nets already stay near max_cap, so do
  # not add an extra buffer stage there.
  if {[string match "data_mem_quad*" $iname]} { continue }
  set box [$inst getBBox]
  set mx0 [expr {[$box xMin] / 1000.0}]; set my0 [expr {[$box yMin] / 1000.0}]
  set mx1 [expr {[$box xMax] / 1000.0}]; set my1 [expr {[$box yMax] / 1000.0}]
  set mcy [expr {($my0 + $my1) / 2.0}]
  foreach it [$inst getITerms] {
    set mn [[$it getMTerm] getName]
    set is_out 0
    if {$is_sram && [regexp {^dout1\[[0-9]+\]$} $mn]} { set is_out 1 }
    if {$is_rom && [regexp {^data\[[0-9]+\]$} $mn]} { set is_out 1 }
    if {!$is_out} { continue }
    set net [$it getNet]
    if {$net eq "NULL" || $net eq ""} { continue }
    set nname [$net getName]
    set pb [$it getBBox]
    set px0 [expr {[$pb xMin] / 1000.0}]; set px1 [expr {[$pb xMax] / 1000.0}]
    set py0 [expr {[$pb yMin] / 1000.0}]; set py1 [expr {[$pb yMax] / 1000.0}]
    set px [expr {($px0 + $px1) / 2.0}]
    set py [expr {($py0 + $py1) / 2.0}]
    # Pick the nearest macro boundary edge for this pin and place the buffer
    # just outside that edge.
    set d_bot [expr {abs($py0 - $my0)}]
    set d_top [expr {abs($py1 - $my1)}]
    set d_left [expr {abs($px0 - $mx0)}]
    set d_right [expr {abs($px1 - $mx1)}]
    set edge bottom; set dmin $d_bot
    if {$d_top < $dmin} { set edge top; set dmin $d_top }
    if {$d_left < $dmin} { set edge left; set dmin $d_left }
    if {$d_right < $dmin} { set edge right; set dmin $d_right }
    if {$edge eq "top"} {
      set x [expr {$px - $buf_w / 2.0}]
      set y [expr {$my1 + 2.0}]
    } elseif {$edge eq "bottom"} {
      set x [expr {$px - $buf_w / 2.0}]
      set y [expr {$my0 - $buf_h - 2.0}]
    } elseif {$edge eq "left"} {
      set x [expr {$mx0 - $buf_w - 2.0}]
      set y [expr {$py - $buf_h / 2.0}]
    } else {
      set x [expr {$mx1 + 2.0}]
      set y [expr {$py - $buf_h / 2.0}]
    }
    set bname "mpin_[string map {. _ \[ _ \] _} $iname]_[string map {\[ _ \] _} $mn]"
    if {[catch {set res [insert_buffer -buffer_cell $buf_cell -net $nname -location [list $x $y] -buffer_name $bname]} e]} {
      puts $logf "ERR $iname $mn $e"
      continue
    }
    set newname [get_property $res name]
    puts $logf "INS $iname $mn $newname pin=$px,$py target=$x,$y"
    incr n
  }
}
puts "INSERTED $n"
close $logf
set_placement_padding -global -left 2 -right 2
detailed_placement
check_placement
write_db $out_db
