# 30 um tap pitch, keep all rows (no row_min_width) so the placer sees the
# same legal regions as the default tapcell flow; halves the tap instance count.
tapcell \
  -distance 30 \
  -tapcell_master "$::env(TAP_CELL_NAME)"

# Remove well-tap cells that fall inside the hard placement blockages in the
# narrow slits between adjacent SRAM macros (these row islands hold no logic).
set block [ord::get_db_block]
set blockages [$block getBlockages]
if {[llength $blockages] > 0} {
  set todel {}
  foreach inst [$block getInsts] {
    if {[[$inst getMaster] getType] ne "CORE_WELLTAP"} { continue }
    set box [$inst getBBox]
    foreach bg $blockages {
      set bb [$bg getBBox]
      if {[$box xMax] > [$bb xMin] && [$box xMin] < [$bb xMax] && \
          [$box yMax] > [$bb yMin] && [$box yMin] < [$bb yMax]} {
        lappend todel $inst
        break
      }
    }
  }
  puts "A2_TAPCELLS_REMOVED [llength $todel]"
  foreach inst $todel { odb::dbInst_destroy $inst }
}
