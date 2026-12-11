#!/usr/bin/env python3
"""Bounded block route: skip the in-process post-DRT antenna loop (it needs 3-5 full DRT rounds
and exceeds the 8 h tool-call limit).  Antenna repair is done afterwards, one round per process,
with integration/student-mini/antenna_round.tcl; the routed 5_2 database and the finish/abstract
views are still produced here.
"""
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_block_run.py')
s = p.read_text()
old = "'\\nexport NUM_CORES = 2\\n# ORFS antenna repair stays in-process for the blocks.\\nexport SKIP_ANTENNA_REPAIR_POST_DRT = 0\\n'"
new = "'\\nexport NUM_CORES = 2\\n# Antenna repair runs afterwards as separate antenna_round.tcl processes.\\nexport SKIP_ANTENNA_REPAIR_POST_DRT = 1\\n'"
if old not in s:
    # fallback: single-quoted variant
    old2 = "export SKIP_ANTENNA_REPAIR_POST_DRT = 0"
    if old2 not in s:
        raise SystemExit('SKIP_ANTENNA line not found')
    s = s.replace(old2, "export SKIP_ANTENNA_REPAIR_POST_DRT = 1", 1)
else:
    s = s.replace(old, new, 1)
p.write_text(s)
print('patched gpu_block_run.py: SKIP_ANTENNA_REPAIR_POST_DRT = 1')
