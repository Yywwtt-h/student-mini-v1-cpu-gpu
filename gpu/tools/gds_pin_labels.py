#!/usr/bin/env python3
"""Locate the vccd1/vssd1 pin labels in a generated OpenRAM GDS after a full OpenRAM init."""
import sys
import os

repo = os.environ.get('OPENRAM_REPO', '/home/ywt/src/OpenRAM-1.2.50')
sys.path.insert(0, repo)
from common import make_openram_package
make_openram_package()
import openram.globals as g
g.init_openram(sys.argv[2])
from openram.base import utils
from openram.tech import GDS

path = sys.argv[1]
name = os.path.basename(path).replace('.gds', '')
pins = utils.get_gds_pins(['vccd1', 'vssd1'], name, path, GDS['unit'])
for key, shapes in pins.items():
    print('PINSHAPE', key, len(shapes))
    for shape in shapes[:10]:
        r = shape.rect
        print('   ', shape.layer, [round(float(v), 2) for v in (r[0].x, r[0].y, r[1].x, r[1].y)])
