GPU_PROJECT = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/project-banked.v
GPU_BLACKBOXES = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/macros-blackboxes.v
export VERILOG_TOP_PARAMS = MEM_PORTS 2 MEM_ADDR_WIDTH 26 MEM_DATA_WIDTH 512 MEM_TAG_WIDTH 10
export DIE_AREA = 0 0 9000 9000
export CORE_AREA = 10 10 8990 8990
export MACRO_PLACEMENT_TCL = /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-ring-9000.tcl
include /home/ywt/gpu-resignoff/sources/ppa/designs/gpu-vortex-b0/common.mk
export NUM_CORES = 2
export VERILOG_FILES := $(filter-out $(COURSE_ROOT)/shared/rtl/vortex_physical_top.sv,$(VERILOG_FILES)) /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/vortex_physical_top.sv /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/gpu_status_command_adapter.sv /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/gpu_fault_memory_adapter.sv
export PLACE_PINS_ARGS = -exclude top:* -exclude bottom:*
export PDN_TCL = /home/ywt/gpu-resignoff/sources/integration/student-mini/gpu_pdn_no_macro.tcl
export GPL_TIMING_DRIVEN = 0
export GPL_ROUTABILITY_DRIVEN = 0
