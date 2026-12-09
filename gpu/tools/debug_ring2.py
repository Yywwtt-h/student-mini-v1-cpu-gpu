#!/usr/bin/env python3
import pathlib
src = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gen_ring_placement.py').read_text()
src = src.replace("    dw, dh = SIZES[data[0][1]]",
                  "    print('Q', q, 'bucket', len(buckets[q]), 'data', len(data), [x[1] for x in data][:3])\n"
                  "    assert data, (q, buckets[q])\n"
                  "    dw, dh = SIZES[data[0][1]]")
ns = {}
exec(compile(src, 'gen2', 'exec'), ns)
