set ROOT /home/ywt/cpu-resignoff/a2
set B $ROOT/backup_iter1
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $B/5_1_grt.odb
read_sdc $B/6_final.sdc
source $FLOW/platforms/sky130hd/setRC.tcl
read_spef $B/6_final.spef
set_propagated_clock [all_clocks]
set block [ord::get_db_block]
puts "BYPASS_START [worst_slack -max] [worst_slack -min]"
set paths [find_timing_paths -path_delay max -slack_max 0.02 -group_path_count 300 -sort_by_slack]
puts "N_PATHS [llength $paths]"
array set done {}
set nremoved 0
foreach p $paths {
  set sp [get_property $p startpoint]
  set spn [get_property $sp full_name]
  if {![string match {*/dout1\[*} $spn]} { continue }
  set slack [get_property $p slack]
  set seq {}
  foreach pt [get_property $p points] {
    set pin [get_property $pt pin]
    set pn [get_property $pin full_name]
    set idx [string last "/" $pn]
    if {$idx <= 0} continue
    set iname [string range $pn 0 [expr {$idx-1}]]
    if {[lsearch -exact $seq $iname] < 0} { lappend seq $iname }
  }
  # mark positions that are wire-named buffer cells
  set isbuf {}
  foreach iname $seq {
    set b 0
    if {[regexp {^wire[0-9]+$} $iname]} { set b 1 }
    lappend isbuf $b
  }
  # iterate runs of consecutive wire buffers and schedule alternate ones
  set i 0
  set L [llength $seq]
  while {$i < $L} {
    if {[lindex $isbuf $i] == 1} {
      set j $i
      while {$j < $L && [lindex $isbuf $j] == 1} { incr j }
      set run [lrange $seq $i [expr {$j-1}]]
      if {[llength $run] >= 2} {
        # remove every second buffer (odd indices within run), leave endpoints
        for {set k 1} {$k < [llength $run]-1} {incr k 2} {
          set target [lindex $run $k]
          if {[info exists done($target)]} continue
          set done($target) 1
          set inst [$block findInst $target]
          if {$inst eq "NULL"} continue
          set in_it ""; set out_it ""; set in_net ""; set out_net ""
          foreach it [$inst getITerms] {
            set io [$it getIoType]
            if {$io eq "INPUT"} { set in_it $it; set in_net [$it getNet] }
            if {$io eq "OUTPUT"} { set out_it $it; set out_net [$it getNet] }
          }
          if {$in_it eq "" || $out_it eq "" || $in_net eq "NULL" || $out_net eq "NULL"} continue
          # require output net has exactly one non-self ITerm load and no BTerms
          set sinks {}
          set ok 1
          foreach it2 [$out_net getITerms] {
            if {[$it2 getInst] eq $inst} continue
            if {[$it2 getIoType] ne "INPUT"} { set ok 0; break }
            lappend sinks $it2
          }
          if {[$out_net getBTerms] ne "" && [llength [$out_net getBTerms]] > 0} { set ok 0 }
          if {!$ok || [llength $sinks] != 1} { continue }
          foreach it2 $sinks {
            $it2 disconnect
            $it2 connect $in_net
          }
          set onet_name [$out_net getName]
          odb::dbInst_destroy $inst
          incr nremoved
          puts "BYPASS $target [$in_net getName] <- $onet_name"
        }
      }
      set i $j
    } else {
      incr i
    }
  }
}
puts "NREMOVED $nremoved"
write_db $ROOT/bypass1.odb
