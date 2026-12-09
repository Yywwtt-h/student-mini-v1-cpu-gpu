#!/usr/bin/env python3
"""Clip the first-iteration boundary budgets to one clock period.

The flat database here is global placement only (no resizing, no routed parasitics), so its
estimated arrivals through the SRAM macros reach tens of nanoseconds.  The frozen budget code
copied arrival + 2.7 ns + slack/2 into set_input_delay, which produced -73 ns block violations
and a repair loop that could not converge (19.5k endpoints).  A boundary crossing cannot
happen after the capturing edge, so the first-iteration budget is clipped to [0, period];
later iterations use the measured path budgets (student_mini_gpu_path_budgets.py).
"""
import pathlib

p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()
old = ("                    if info['driver'] == q:\n"
       "                        sdc.append(f'set_output_delay {args.period - x:.3f} -clock core_clock [get_ports {{{sdc_name}}}]')\n")
new = ("                    x = min(max(x, 0.0), args.period)\n"
       "                    if info['driver'] == q:\n"
       "                        sdc.append(f'set_output_delay {args.period - x:.3f} -clock core_clock [get_ports {{{sdc_name}}}]')\n")
if old not in s:
    raise SystemExit('sdc append block not found')
s = s.replace(old, new, 1)
p.write_text(s)
print('clipped block boundary budgets to one period')
