# PRE_GLOBAL_ROUTE hook of the GPU quadrant blocks with calibrated parasitics.
# Reconstructed 2026-12-09: prepare_student_mini_gpu_quadrants.py --rc-scale names this file, but the
# frozen package does not ship it.  It applies the calibrated wire RC values (rc_calibrated.tcl) before
# the global-route estimate and then the congestion-tolerance wrapper (grt_allow_congestion.tcl) that
# every block run uses.
source [file join [file dirname [info script]] rc_calibrated.tcl]
source [file join [file dirname [info script]] grt_allow_congestion.tcl]
puts "STUDENT_MINI_PRE_GLOBAL_ROUTE_CALIBRATED"
