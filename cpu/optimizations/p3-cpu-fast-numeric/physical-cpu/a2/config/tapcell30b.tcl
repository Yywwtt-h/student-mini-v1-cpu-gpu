# 30 um tap pitch, keep all rows (no row_min_width) so the placer sees the
# same legal regions as the default tapcell flow; halves the tap instance count.
tapcell \
  -distance 30 \
  -tapcell_master "$::env(TAP_CELL_NAME)"
