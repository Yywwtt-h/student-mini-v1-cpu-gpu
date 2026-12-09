# GPU chip-level constraint of the assembled four-quadrant design (10 ns, 100 MHz).
# Reconstructed 2026-12-09: this file is referenced by prepare_student_mini_gpu_top.py and
# integration/student-mini/eco_chip_io.tcl but is not present in the frozen package sources.
# Content follows ppa/common/constraint.sdc plus the virtual chip-I/O clock described in
# eco_chip_io.tcl ("0.5 ns external delay against the virtual io_clock"): the blocks budget
# 2.5 ns of block clock-tree insertion and the top tree adds ~2 ns, so the chip I/O virtual
# clock latency is 4.5 ns.
set clk_period 10.000
create_clock -name core_clock -period $clk_period [get_ports clk_i]
create_clock -name io_clock -period $clk_period
set_clock_latency 4.5 [get_clocks io_clock]
# OpenSTA supports collection filters but not Synopsys remove_from_collection.
set data_inputs [get_ports -filter "direction == input && name != clk_i" *]
set_input_delay 0.5 -clock io_clock $data_inputs
set_output_delay 0.5 -clock io_clock [all_outputs]
