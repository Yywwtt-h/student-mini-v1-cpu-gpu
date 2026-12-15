set ROOT /home/ywt/cpu-resignoff/a2
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set db_file $::env(STA_DB)
set sdc_file $::env(STA_SDC)
set spef_file $::env(STA_SPEF)
set prefix $::env(STA_PREFIX)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $db_file
read_sdc $sdc_file
source $FLOW/platforms/sky130hd/setRC.tcl
read_spef $spef_file
set_propagated_clock [all_clocks]
puts "WORST_SETUP=[worst_slack -max] WORST_HOLD=[worst_slack -min]"
puts "TNS_SETUP=[total_negative_slack -max] TNS_HOLD=[total_negative_slack -min]"
report_checks -path_delay max -slack_max 0.05 -group_path_count 100 -endpoint_path_count 1 -sort_by_slack -fields {slew cap input_pins fanout} -digits 4 > ${prefix}_setup_paths.rpt
report_checks -path_delay min -slack_max 0.05 -group_path_count 100 -endpoint_path_count 1 -sort_by_slack -fields {slew cap input_pins fanout} -digits 4 > ${prefix}_hold_paths.rpt
set paths [find_timing_paths -path_delay max -slack_max 0.0 -group_path_count 500 -sort_by_slack]
puts "NVIOL_SETUP=[llength $paths]"
foreach p $paths {
  set sp [get_property $p startpoint]
  set ep [get_property $p endpoint]
  puts "EP slack=[get_property $p slack] endpoint=[get_property $ep full_name] start=[get_property $sp full_name]"
}
puts "STA_DONE"
