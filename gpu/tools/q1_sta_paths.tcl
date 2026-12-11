read_liberty /home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
foreach lib [glob /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/*/*_TT_1p8V_25C.lib] { read_liberty $lib }
read_verilog /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.v
link_design vortex_physical_top_q1
read_sdc /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.sdc
read_spef /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.spef
set_propagated_clock [all_clocks]
puts "=== SETUP WORST"
report_checks -path_delay max -group_path_count 5 -format full_clock_expanded -digits 3
puts "=== HOLD WORST"
report_checks -path_delay min -group_path_count 2 -format full_clock_expanded -digits 3
puts "=== WNS"
report_worst_slack -max -digits 3
report_tns -max -digits 3
report_worst_slack -min -digits 3
puts "STA_DONE"
