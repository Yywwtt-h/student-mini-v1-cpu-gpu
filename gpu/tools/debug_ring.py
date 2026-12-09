#!/usr/bin/env python3
import pathlib, re, collections
src = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gen_ring_placement.py').read_text()
ns = {}
exec(compile(src.replace('lines = [', 'print("BUCKETS", {q: [(i[1], i[2]) for i in buckets[q]] for q in range(4)});print("INST", len(instances))\nlines = ['), 'gen', 'exec'), ns)
