####################################
# global connections
####################################
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDD$} -power
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDDPE$}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^VDDCE$}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {VPWR}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {VPB}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^VSS$} -ground
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^VSSE$}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {VGND}
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {VNB}
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^vccd1$} -power
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^vssd1$} -ground
add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^vdd$} -power
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^vss$} -ground
global_connect
####################################
# voltage domains
####################################
set_voltage_domain -name {CORE} -power {VDD} -ground {VSS}
####################################
# standard cell grid
####################################
define_pdn_grid -name {grid} -voltage_domains {CORE} -pins {met5}
add_pdn_stripe -grid {grid} -layer {met1} -width {0.48} -pitch {5.44} -offset {0} -followpins
add_pdn_stripe -grid {grid} -layer {met4} -width {1.600} -pitch {27.140} -offset {13.570}
add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset {13.600}
add_pdn_connect -grid {grid} -layers {met1 met4}
add_pdn_connect -grid {grid} -layers {met4 met5}
####################################
# macro grids
####################################
# ROM banks have met5 power pins, so they need vertical met4 straps in the
# macro grid to connect those pins to the met5 power grid.
define_pdn_grid -name {CORE_rom_grid} -voltage_domains {CORE} -macro \
  -instances {u_rom.bank_00 u_rom.bank_01 u_rom.bank_02 u_rom.bank_03 \
    u_rom.bank_04 u_rom.bank_05 u_rom.bank_06 u_rom.bank_07 u_rom.bank_08 \
    u_rom.bank_09 u_rom.bank_10 u_rom.bank_11 u_rom.bank_12} \
  -orient {R0 R180 MX MY} -halo {2.0 2.0 2.0 2.0} -grid_over_boundary
add_pdn_stripe -grid {CORE_rom_grid} -layer {met4} -width {1.600} -pitch {27.140} -offset 13.570
add_pdn_connect -grid {CORE_rom_grid} -layers {met4 met5}

# SRAM macros have met4 power pins (vccd1/vssd1 rings) that connect directly
# to the met5 grid.  Do NOT add vertical met4 macro straps here: straps placed
# over the SRAM boundary overlap the met4 data pins on the top/bottom edges
# (e.g. dout1[7]/dout1[20]) and create unfixable VSS shorts.
define_pdn_grid -name {CORE_sram_grid} -voltage_domains {CORE} -macro \
  -instances {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.bank0 \
    VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.bank1 \
    VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.bank0 \
    VexRiscv.dataCache_1.ways_0_data_merged.0.0.bank0 \
    VexRiscv.dataCache_1.ways_0_data_merged.0.0.bank1 \
    VexRiscv.dataCache_1.ways_0_tags.0.0.bank0 \
    data_mem_quad0.0.0.bank0 data_mem_quad1.0.0.bank0 \
    data_mem_quad2.0.0.bank0 data_mem_quad3.0.0.bank0 \
    sram.0.0.bank0 sram.0.0.bank1 sram.0.0.bank2 sram.0.0.bank3 \
    tag_mem.0.0.bank0} \
  -orient {R0 R180 MX MY} -halo {2.0 2.0 2.0 2.0} -grid_over_boundary
add_pdn_connect -grid {CORE_sram_grid} -layers {met4 met5}
