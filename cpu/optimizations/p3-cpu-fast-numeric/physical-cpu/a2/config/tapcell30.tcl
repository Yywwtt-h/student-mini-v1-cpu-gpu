# ORFS sky130hd tapcell with:
#  * 30 um row pitch (instead of 14 um): the die is macro-dominated, the extra
#    taps only bloat the database;
#  * row_min_width 100 um: drops the sliver row segments left between macros,
#    keeping the rows that the placer can actually use and keeping pdngen's
#    followpin count small.
tapcell \
  -distance 30 \
  -tapcell_master "$::env(TAP_CELL_NAME)" \
  -row_min_width 100
