#!/usr/bin/env python3
"""Cut the placed flat GPU into the four quadrant partitions and record the stage.

Runs integration/student-mini/gpu_quadrant_partition.tcl on the placed database and writes
a completion.json that binds the flat inputs and the produced partition files.  The frozen
package's orchestration expected this stage record but did not ship the driver; this rebuild
records the same facts (inputs, outputs, hashes) truthfully.
"""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
FLOW = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow')
OPENROAD = pathlib.Path('/home/ywt/.local/bin/openroad')
OUT_ROOT = ROOT / 'build/student-mini/gpu-quadrant-partition'
BANK = ROOT / 'build/openram/vortex-banked'
STD_LIB = FLOW / 'platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
RC = FLOW / 'platforms/sky130hd/setRC.tcl'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) not in (5, 6):
        raise SystemExit('usage: gpu_partition_stage.py <placed.odb> <placed.sdc> <flat-config.mk> <parent.json> [split "xb yl xt yr"]')
    odb, sdc, config, parent = (pathlib.Path(x).resolve() for x in sys.argv[1:5])
    split = sys.argv[5] if len(sys.argv) == 6 else ''
    libs = [STD_LIB, *sorted(BANK.glob('*/*_TT_1p8V_25C.lib'))]
    tcl = ROOT / 'integration/student-mini/gpu_quadrant_partition.tcl'
    inputs = [tcl, odb, sdc, config, parent, RC, *libs]
    bindings = {str(p): sha(p) for p in inputs}
    knobs = {k: os.environ.get(k) for k in ('STUDENT_MINI_CRIT_THR', 'STUDENT_MINI_CONE_THR',
                                            'STUDENT_MINI_MAX_NET_FANOUT', 'STUDENT_MINI_FEEDTHROUGH_PASSES')}
    key = hashlib.sha256(json.dumps(dict(bindings=bindings, split=split, knobs=knobs), sort_keys=True).encode()).hexdigest()
    work = OUT_ROOT / key
    work.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PATH='/usr/bin:/bin',
               STUDENT_MINI_LIBS=' '.join(str(p) for p in libs),
               STUDENT_MINI_ODB=str(odb), STUDENT_MINI_SDC=str(sdc),
               STUDENT_MINI_OUT=str(work), STUDENT_MINI_RC=str(RC))
    if split:
        env['STUDENT_MINI_SPLIT'] = split
    log = work / 'partition.log'
    with log.open('w') as f:
        code = subprocess.call(['stdbuf', '-oL', '-eL', str(OPENROAD), '-exit', '-no_splash', str(tcl)],
                               env=env, stdout=f, stderr=subprocess.STDOUT)
    outputs = [work / n for n in ('quad.v', 'nets.tsv', 'ports.tsv', 'macros.tsv')]
    text = log.read_text(errors='replace')
    result = dict(status='HOLD', bindings=bindings, split=split, knobs=knobs,
                  flat_odb=str(odb), flat_sdc=str(sdc), flat_config=str(config),
                  parent=str(parent), clock_period_ns=10)
    try:
        if code:
            raise RuntimeError(f'partition tcl exited {code}')
        missing = [str(p) for p in outputs if not p.is_file() or not p.stat().st_size]
        if missing:
            raise ValueError(f'missing partition output: {missing}')
        removed = re.findall(r'STUDENT_MINI_PHYSICAL_ONLY_REMOVED (\d+)', text)
        nets = len((work / 'nets.tsv').read_text().splitlines())
        macros = len((work / 'macros.tsv').read_text().splitlines())
        quads = re.findall(r'^module (\S+_q[0-3])\b', (work / 'quad.v').read_text(), re.M)
        if len(quads) != 4:
            raise ValueError(f'partition modules: {quads}')
        result.update(status='GPU_QUADRANT_PARTITION_STAGE_PASS',
                      reason='placed flat design cut into four quadrant modules at the 7400 um die',
                      physical_only_removed=int(removed[-1]) if removed else None,
                      cut_nets=nets, macros=macros, quadrants=quads,
                      artifacts={p.name: sha(p) for p in outputs})
        json.dump(result, open(work / 'completion.json', 'w'), indent=2)
        print(json.dumps(dict(work=str(work), status=result['status'], cut_nets=nets, macros=macros,
                              removed=result['physical_only_removed'], quadrants=quads)))
    except Exception as error:
        result['reason'] = f'{type(error).__name__}: {error}'
        json.dump(result, open(work / 'completion.json', 'w'), indent=2)
        print(json.dumps(dict(work=str(work), status=result['status'], reason=result['reason'])))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
