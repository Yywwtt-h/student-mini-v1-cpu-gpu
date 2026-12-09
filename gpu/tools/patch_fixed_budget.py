#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()
if '--fixed-budget' in s:
    print('already patched')
else:
    old = "    parser.add_argument('--flat-budgets', type=float, metavar='LATENCY',"
    new = ("    parser.add_argument('--fixed-budget', type=float, default=0.0,\n"
           "                        help='constant crossing time (ns) for every cut net, overriding the "
           "flat-placement arrival')\n"
           "    parser.add_argument('--flat-budgets', type=float, metavar='LATENCY',")
    if old not in s:
        raise SystemExit('arg not found')
    s = s.replace(old, new, 1)
    p.write_text(s)
    print('added --fixed-budget arg')
s = p.read_text()
old = "                    x = min(max(x, 0.0), args.period)\n"
new = ("                    if args.fixed_budget:\n"
       "                        x = args.fixed_budget\n"
       "                    x = min(max(x, 0.0), args.period)\n")
if old in s and 'x = args.fixed_budget' not in s:
    s = s.replace(old, new, 1)
    p.write_text(s)
    print('added fixed-budget override')
else:
    print('override already present or pattern missing')
