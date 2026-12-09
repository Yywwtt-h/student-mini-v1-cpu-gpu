#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow/scripts/floorplan.tcl')
s = p.read_text()
old = '''if { $::env(REMOVE_ABC_BUFFERS) } {
  # remove buffers inserted by yosys/abc
  log_cmd remove_buffers
} else {
  # Skip clone & split
  repair_timing_helper -setup -skip_last_gasp -sequence "unbuffer,sizeup,swap,vt_swap"
}'''
new = '''if { $::env(REMOVE_ABC_BUFFERS) } {
  # remove buffers inserted by yosys/abc
  log_cmd remove_buffers
} elseif { [env_var_exists_and_non_empty STUDENT_MINI_SKIP_FLOORPLAN_REPAIR] } {
  # Rebuild-only switch (not part of the frozen package): the flat database exists solely to
  # place cells and macros before the quadrant cut, so the wire-load repair of ~50k endpoints is
  # skipped here.  The block and top signoff runs never set STUDENT_MINI_SKIP_FLOORPLAN_REPAIR.
  puts "STUDENT_MINI_SKIP_FLOORPLAN_REPAIR: skipping the wire-load repair_timing pass"
} else {
  # Skip clone & split
  repair_timing_helper -setup -skip_last_gasp -sequence "unbuffer,sizeup,swap,vt_swap"
}'''
if old not in s:
    raise SystemExit('floorplan repair block not found')
p.write_text(s.replace(old, new))
print('patched floorplan.tcl')
