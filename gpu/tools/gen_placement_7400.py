#!/usr/bin/env python3
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
sys.path.insert(0, str(ROOT))
from scripts.generate_vortex_macro_placements import reachable_instances, pack, render_tcl, parse_lef

mapped_path = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-macro-boundary/f684124d3bdf8cb2a70209b402395e1e821bf97cfef0ec462250b8fded0f7c5a/mapped.json')
mapped = json.loads(mapped_path.read_text())
plan = json.loads((ROOT / 'grading/evidence/vortex-physical/openram-banked-logical-plan.json').read_text())
names = sorted({v['macro_name'] for v in plan['variants'] if v.get('physical_macro', True)})
print('macros', names)
instances = reachable_instances(mapped, set(names), top='vortex_physical_top', prefix='')
sizes = {}
for name in names:
    lef = ROOT / 'build/openram/vortex-banked' / name / (name + '.lef')
    sizes[name] = parse_lef(lef)[0]
placements = pack(instances, sizes, origin=(100.25, 100.76), limit=(7299.75, 7299.75))
out = ROOT / 'build/student-mini/gpu-flat-fault/macro-placement-7400.tcl'
out.write_text(render_tcl(placements))
print('wrote', out, 'instances', len(instances))
