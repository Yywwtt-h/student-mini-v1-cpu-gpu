set ROOT /home/ywt/cpu-resignoff/a2
set R $ROOT/work/results/sky130hd/cpu_student_mini_physical_top_asic/a2host
set FLOW /home/ywt/cpu-resignoff/orfs-flow/flow
set in_db $::env(SE_IN_DB)
set in_sdc $::env(SE_IN_SDC)
set in_spef $::env(SE_IN_SPEF)
set out_db $::env(SE_OUT_DB)
read_liberty $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_$b/q$b/student_mini_cpu_rom_bank_${b}_typ.lib
}
read_db $in_db
read_sdc $in_sdc
source $FLOW/platforms/sky130hd/setRC.tcl
read_spef $in_spef
set_propagated_clock [all_clocks]
set_placement_padding -global -left 2 -right 2
puts "SE_START setup=[worst_slack -max] hold=[worst_slack -min]"
if {[catch {repair_design -verbose} e]} { puts "REPAIR_DESIGN_ERR $e" }
puts "SE_AFTER_DESIGN setup=[worst_slack -max] hold=[worst_slack -min]"
if {[catch {repair_timing -setup -hold -setup_margin 0.15 -hold_margin 0.05 -repair_tns 100 -verbose} e]} { puts "REPAIR_TIMING1_ERR $e" }
detailed_placement
puts "SE_AFTER_TIMING1 setup=[worst_slack -max] hold=[worst_slack -min]"
if {[catch {repair_timing -setup -hold -setup_margin 0.05 -hold_margin 0.05 -repair_tns 100 -verbose} e]} { puts "REPAIR_TIMING2_ERR $e" }
detailed_placement
check_placement
puts "SE_AFTER_TIMING2 setup=[worst_slack -max] hold=[worst_slack -min]"
write_db $out_db
