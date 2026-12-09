#!/usr/bin/env python3
"""Collect the A2 routed artifacts and reports into this repository."""
import argparse
import gzip
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / 'results'
RESULTS = Path('/home/ywt/cpu-resignoff/mini/a2/orfs/results/sky130hd/cpu_student_mini_physical_top_asic/a2top')
LOGS = Path('/home/ywt/cpu-resignoff/mini/a2/orfs/logs/sky130hd/cpu_student_mini_physical_top_asic/a2top')
SIM = Path('/home/ywt/cpu-resignoff/mini/a2/sim')


def gz(src, dst):
    with src.open('rb') as f, gzip.open(dst, 'wb', compresslevel=6) as g:
        shutil.copyfileobj(f, g)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sim', type=Path, default=SIM)
    args = parser.parse_args()
    RES.mkdir(parents=True, exist_ok=True)
    (RES / 'netlist').mkdir(exist_ok=True)
    (RES / 'sta').mkdir(exist_ok=True)
    (RES / 'sim').mkdir(exist_ok=True)
    for name in ('6_final.v', '6_final.sdf', '6_final.spef'):
        gz(RESULTS / name, RES / 'netlist' / (name + '.gz'))
    for name in ('6_final.sdc', '6_final.def'):
        shutil.copy2(RESULTS / name, RES / 'netlist' / name)
    for name in ('setup.rpt', 'hold.rpt', 'wns.rpt', 'tns.rpt'):
        if (RESULTS / name).exists():
            shutil.copy2(RESULTS / name, RES / 'sta' / name)
    for stage in ('1_synth', '2_1_floorplan', '3_1_place_gp_skip_io', '3_3_place_gp',
                  '4_1_cts', '5_1_grt', '5_2_route', '6_report'):
        path = LOGS / (stage + '.json')
        if path.exists():
            shutil.copy2(path, RES / 'sta' / (stage + '.json'))
    sim = args.sim
    for name in ('console.out', 'sim.log', 'compile.log', '6_final_icarus.sdf'):
        src = sim / name
        if src.exists():
            if name.endswith('.sdf'):
                gz(src, RES / 'sim' / (name + '.gz'))
            else:
                shutil.copy2(src, RES / 'sim' / name)
    print('collected into', RES)


if __name__ == '__main__':
    main()
