# Detailed worst-path report used by the GPU hand-calculation evidence.
# Same library/netlist/SPEF/SDC graph as the v3 full-chip sign-off STA, but
# asks OpenSTA for per-stage capacitance, slew, fanout, input pin and net.
foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
foreach {inst netlist spef} $env(STUDENT_MINI_BLOCKS) { read_verilog $netlist }
read_verilog $env(STUDENT_MINI_TOP_V)
link_design $env(STUDENT_MINI_TOP)
read_sdc $env(STUDENT_MINI_SDC)
set_propagated_clock [all_clocks]
if {$env(STUDENT_MINI_TOP_SPEF) ne ""} { read_spef $env(STUDENT_MINI_TOP_SPEF) }
foreach {inst netlist spef} $env(STUDENT_MINI_BLOCKS) { read_spef -path $inst $spef }
set rpt $env(STUDENT_MINI_FIELDS_REPORT)
report_checks -path_delay max -group_path_count 1 \
    -format full_clock_expanded \
    -fields {capacitance slew fanout input_pin net} \
    -digits 4 -no_line_splits > $rpt
puts "STUDENT_MINI_FIELDS_WORST_SLACK"
report_worst_slack -max -digits 3
puts "STUDENT_MINI_FIELDS_COMPLETE"
