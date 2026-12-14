#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/integration/student-mini/antenna_round.tcl')
s = p.read_text()
if 'STUDENT_MINI_ANTENNA_ITERS' in s:
    print('already patched')
    raise SystemExit(0)
old = 'switch -- $mode {\n  ""       { repair_antennas -allow_congestion }\n  "jumper" { repair_antennas -allow_congestion -jumper_only }\n  "diode"  { repair_antennas -allow_congestion -diode_only }'
new = ('set iters [expr {[info exists env(STUDENT_MINI_ANTENNA_ITERS)] ? $env(STUDENT_MINI_ANTENNA_ITERS) : 1}]\n'
       'switch -- $mode {\n'
       '  ""       { repair_antennas -allow_congestion -iterations $iters }\n'
       '  "jumper" { repair_antennas -allow_congestion -jumper_only -iterations $iters }\n'
       '  "diode"  { repair_antennas -allow_congestion -diode_only -iterations $iters }')
if old not in s:
    raise SystemExit('switch block not found')
p.write_text(s.replace(old, new, 1))
print('patched antenna_round.tcl with STUDENT_MINI_ANTENNA_ITERS')
