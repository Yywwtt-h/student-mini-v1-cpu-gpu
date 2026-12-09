# Post-final-report hook: write the gate-level SDF used by Icarus.
set report_dir $::env(REPORTS_DIR)
write_sdf -include_typ -divider / $::env(RESULTS_DIR)/6_final.sdf
report_checks -path_delay max -format summary -digits 4 > $report_dir/setup.rpt
report_checks -path_delay min -format summary -digits 4 > $report_dir/hold.rpt
report_wns > $report_dir/wns.rpt
report_tns > $report_dir/tns.rpt
puts "A2_SDF_WRITTEN $::env(RESULTS_DIR)/6_final.sdf"
