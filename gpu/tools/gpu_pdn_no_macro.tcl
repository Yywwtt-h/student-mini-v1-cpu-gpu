# Rebuild workaround PDN for the flat GPU, the quadrant blocks and (std grid only) the runs that use the
# OpenRAM 1.2.50 macros generated with route_supplies=False.
#
# Deviation from ppa/integration platform PDN: OpenRAM 1.2.50 with the a2-verified recipe
# (route_supplies=False) writes the vccd1/vssd1 abutment pins WITHOUT metal geometry, and its supply
# router (route_supplies=True/"ring") does not terminate on these arrays (it loops in connect_vbus),
# so the platform's macro grids met4-met5 generate no shapes and pdngen aborts (PDN-0233).  This grid
# keeps the standard-cell grid and the block/top met5 power pins exactly as the platform file does and
# drops only the macro grids; the macro supply iterms are still bound to VDD/VSS through
# ppa/openram/connect_openram_power.tcl (global_connect).  Macro-internal supply connectivity is therefore
# NOT part of this rebuild's physical evidence (recorded as a known rebuild gap, not as a pass).
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDD$} -power
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDDPE$}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDDCE$}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {VPWR}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {VPB}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^VSS$} -ground
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^VSSE$}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {VGND}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {VNB}
global_connect
set_voltage_domain -name {CORE} -power {VDD} -ground {VSS}
define_pdn_grid -name {grid} -voltage_domains {CORE} -pins {met5}
add_pdn_stripe -grid {grid} -layer {met1} -width {0.48} -pitch {5.44} -offset {0} -followpins
add_pdn_stripe -grid {grid} -layer {met4} -width {1.600} -pitch {27.140} -offset {13.570}
if {[info exists ::env(STUDENT_MINI_BLOCK_MET5_OFFSET)]} {
  add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset $::env(STUDENT_MINI_BLOCK_MET5_OFFSET)
} elseif {[info exists ::env(STUDENT_MINI_TOP_MET5_OFFSET)]} {
  add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset $::env(STUDENT_MINI_TOP_MET5_OFFSET)
} else {
  add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset {13.600}
}
add_pdn_connect -grid {grid} -layers {met1 met4}
add_pdn_connect -grid {grid} -layers {met4 met5}
