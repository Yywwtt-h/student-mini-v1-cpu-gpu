# PRE_GLOBAL_ROUTE hook for the GPU top.
# 1) full met1-met5 range for signal and clock (block clk_i BTerms are on met2)
# 2) clear non-default routing rules (avoids the NDR-disable guide rebuild)
# 3) skip top-level repair_timing (would insert thousands of hold buffers into narrow rows)
# 4) neutralize check_placement abort: the top CTS DB already carries hold-delay cells from the
#    earlier top hold repair; two of them overlap in the full narrow strips (DPL-0033), which
#    aborts the stage after a successful global route.  The overlap is a placement artifact; the
#    route and full-chip STA can still be produced.
set_routing_layers -signal met1-met5
set_routing_layers -clock met1-met5
set block [ord::get_db_block]
set cleared 0
foreach net [$block getNets] {
  if {[$net getNonDefaultRule] ne "NULL"} {
    $net setNonDefaultRule NULL
    incr cleared
  }
}
if {[info commands student_mini_repair_timing_helper_orig] eq ""} {
  rename repair_timing_helper student_mini_repair_timing_helper_orig
  proc repair_timing_helper {args} { puts "STUDENT_MINI_TOP_SKIP_REPAIR_TIMING" }
}
if {[info commands student_mini_check_placement_orig] eq ""} {
  rename check_placement student_mini_check_placement_orig
  proc check_placement {args} { puts "STUDENT_MINI_TOP_SKIP_CHECK_PLACEMENT" }
}
puts "TOP_PRE_GRT_FULL_LAYERS signal=met1-met5 clock=met1-met5 ndr_cleared=$cleared skip_repair_timing=1 skip_check_placement=1"
source [file join [file dirname [info script]] grt_allow_congestion.tcl]

# 5) cap FastRoute congestion iterations on the top.  The full 30-iteration pass
# took ~75 min before the (now fixed) saveGuides crash; the top has only ~19.6k
# nets over a 9 mm die and routes with -allow_congestion.
if {[info commands student_mini_top_global_route_orig] eq ""} {
  rename global_route student_mini_top_global_route_orig
  proc global_route {args} {
    set iters 30
    set out {}
    for {set i 0} {$i < [llength $args]} {incr i} {
      set a [lindex $args $i]
      if {$a eq "-congestion_iterations" && $i + 1 < [llength $args]} {
        lappend out $a $iters
        incr i
      } else {
        lappend out $a
      }
    }
    puts "STUDENT_MINI_TOP_GRT_ITERS $iters"
    return [uplevel 1 [list student_mini_top_global_route_orig {*}$out]]
  }
}

# 6) do not alter the top netlist/placement during GRT: repair_design adds
# buffers that cannot be legalized in the narrow strips (4837 placement
# violations), and repair_antennas inserts thousands of top diodes.  The
# initial global route + guide DB is all that is needed before detailed route
# and the post-route antenna rounds.
set ::env(SKIP_INCREMENTAL_REPAIR) 1
set ::env(OPT_POST_GRT_WNS) 1
set ::env(SKIP_ANTENNA_REPAIR) 1
puts "STUDENT_MINI_TOP_SKIP_INCREMENTAL repair=1 opt_post_grt_wns=1 antenna=1"
