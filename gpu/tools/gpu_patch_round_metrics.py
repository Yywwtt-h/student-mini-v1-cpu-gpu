#!/usr/bin/env python3
"""Patch a block's ORFS 5_2_route.json with the accepted antenna round's real DRC/antenna counts.

usage: gpu_patch_round_metrics.py <key> <round-drc-file> <antenna-json>
The round's DRC report counts `violation type:` entries; the driver's antenna.json records the
post-round antenna net count.  These replace the stale in-process detailed_route metrics so the
block completion and the top/full-chip evidence cite the actual accepted database.
"""
import json
import pathlib
import re
import sys

FLOW = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow')
DESIGN = {'q0_LL': 'vortex_physical_top_q0', 'q1_LR': 'vortex_physical_top_q1',
          'q2_UL': 'vortex_physical_top_q2', 'q3_UR': 'vortex_physical_top_q3'}


def main():
    key = sys.argv[1]
    drc = pathlib.Path(sys.argv[2])
    ant = pathlib.Path(sys.argv[3])
    n_drc = len(re.findall(r'^violation type:', drc.read_text(errors='replace'), re.M)) if drc.is_file() else None
    state = json.loads(ant.read_text())
    after = state['rounds'][-1].get('antenna_after') if state.get('rounds') else None
    p = FLOW / 'logs/sky130hd' / DESIGN[key] / f'student-mini-gpu-block-{key}' / '5_2_route.json'
    d = json.loads(p.read_text())
    d['detailedroute__route__drc_errors'] = n_drc
    d['detailedroute__antenna__violating__nets'] = after
    d['detailedroute__antenna__violating__pins'] = after
    d['student_mini_round_metrics'] = True
    p.write_text(json.dumps(d, indent=2) + '\n')
    print(json.dumps(dict(key=key, drc=n_drc, antenna_after=after, path=str(p))))


if __name__ == '__main__':
    raise SystemExit(main())
