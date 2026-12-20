#!/usr/bin/env python3
"""Reconstruct the release-equivalent mapped GPU RTL boundary for gate replay.

The frozen routed GPU netlist was synthesised from a later boundary than the
earlier `boundary-icache-timing` replay copy.  Feature checks on the routed
netlist show all of the following RTL-side patches:

  * FPU divide/sqrt sign-cut + initial-difference (57 enabled cycles,
    `sign_reg`, 26 SRT stages, `i_full_diff`);
  * 3-cycle signed 33x33 ALU multiplier cut (`g_mini_cut`);
  * SRAM idle-read retention (`held_data_q` / `read_live_q`);
  * instruction-cache latency 2 -> 3;
  * FMA partial-product split and registered pending-read perf delta;
  * bus-fault physical top/adapters.

This script starts from the pinned vendor checkout (`/home/ywt/src/vortex`,
same SHA-256 for VX_fdivsqrt_unit.sv and VX_multiplier.sv recorded in the
release proofs), applies the final FPU/multiplier overlays, exports mapped
RTL with sv2v, binds the audited OpenRAM macros, and applies the hold-idle,
icache-pipeline and timing-boundary patches.  It writes a self-contained
boundary directory usable by `native_trace_gpu_rtl.py` and prints hashes;
no proof or release evidence is modified.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path('/home/ywt/gpu-resignoff/sources')
VENDOR = Path('/home/ywt/src/vortex')
TOOLS = Path('/home/ywt/tools/vortex-tools')
OUT_DEFAULT = Path('/home/ywt/gpu-resignoff/final-recon')


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from scripts.student_mini import sha as src_sha
    from scripts.student_mini_gpu_initial_difference import project as fpu_project
    from scripts.student_mini_gpu_multiplier_overlay import create_overlay, CONFIGS
    from scripts.student_mini_gpu_binding_cuts import hold_idle_read_output
    from scripts.student_mini_gpu_icache_pipeline import pipeline_icache
    from scripts.prepare_student_mini_gpu_timing_boundary import patch as timing_patch
    from scripts.generate_vortex_openram_bindings import generate

    out = Path(os.environ.get('FINAL_BOUNDARY_OUT', str(OUT_DEFAULT)))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    raw_fpu = (VENDOR / 'hw/rtl/fpu/VX_fdivsqrt_unit.sv').read_text()
    raw_mul = (VENDOR / 'hw/rtl/libs/VX_multiplier.sv').read_text()
    assert src_sha(VENDOR / 'hw/rtl/fpu/VX_fdivsqrt_unit.sv') == \
        '15c12fd00e9fabd8abde8361aead816b3ed358625d4d2ef4cf065f449889713f'
    assert src_sha(VENDOR / 'hw/rtl/libs/VX_multiplier.sv') == \
        '2262edce9571335796e973d6b68e5d3edd7d88e40abf139f6e7e5fe77ae6ec36'

    cut = fpu_project(raw_fpu)
    assert 'sign_reg' in cut and 'parameter LATENCY = 57,' in cut
    assert 'localparam NR_STAGES = NR_BITS;' in cut
    overlay = out / 'overlay'
    create_overlay(VENDOR, overlay, cut)
    build = out / 'vortex-build'
    build.mkdir()
    env = dict(os.environ, CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='', MAKEFLAGS='-j2')

    def run(cmd, name, cwd, timeout=3600):
        then = time.monotonic()
        with (out / f'{name}.log').open('w') as log:
            code = subprocess.call(cmd, cwd=str(cwd), env=env,
                                   stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        print(f'{name}: rc={code} seconds={time.monotonic() - then:.1f}', flush=True)
        if code:
            raise SystemExit(f'{name} failed')

    run([str(overlay / 'configure'), '--xlen=32', '--tooldir=' + str(TOOLS),
         '--osversion=ubuntu/focal', '--prefix=' + str(out / 'install')],
        'configure', build, 300)
    run(['make', '-j2', '-C', str(build / 'hw/syn/yosys'), 'gen-sources', 'PERF=1',
         'CONFIGS=' + CONFIGS, 'PREFIX=' + str(out / 'mini'),
         'SV2V=' + str(TOOLS / 'sv2v/bin/sv2v'),
         'VERILATOR=' + str(TOOLS / 'verilator/bin/verilator')],
        'generate', out, 1800)
    project = out / 'mini_Vortex/project.v'
    if not project.is_file() or project.stat().st_size == 0:
        raise SystemExit('gen-sources produced no project.v')

    plan = json.loads((ROOT / 'grading/evidence/vortex-physical/'
                       'openram-banked-logical-plan.json').read_text())
    transformed, blackboxes, _mapping = generate(plan, project.read_text())
    assert transformed.count('  reg read_seen_q;') == 2, 'expected SP and DP wrapper seams'
    transformed = hold_idle_read_output(transformed)
    transformed = pipeline_icache(transformed)
    transformed = timing_patch(transformed)
    assert len(re.findall(r'localparam \w+_LATENCY = 3;', transformed)) == 1
    features = {
        'held_data_q': transformed.count('held_data_q'),
        'read_live_q': transformed.count('read_live_q'),
        'g_mini_cut': transformed.count('g_mini_cut'),
        'sign_reg': transformed.count('sign_reg'),
        'i_full_diff': transformed.count('i_full_diff'),
        'pp_lo_q': transformed.count('pp_lo_q'),
        'perf_mem_pending_delta_q': transformed.count('perf_mem_pending_delta_q'),
    }
    for key in ('held_data_q', 'read_live_q', 'g_mini_cut', 'sign_reg', 'i_full_diff'):
        assert features[key] > 0, f'missing expected final-boundary feature {key}'

    boundary = out / 'boundary'
    boundary.mkdir()
    (boundary / 'project-banked.v').write_text(transformed)
    (boundary / 'macros-blackboxes.v').write_text(blackboxes)
    for src, dst in [
        ('integration/student-mini/gpu_fault_physical_top.sv', 'vortex_physical_top.sv'),
        ('integration/student-mini/gpu_status_command_adapter.sv', 'gpu_status_command_adapter.sv'),
        ('integration/student-mini/gpu_fault_memory_adapter.sv', 'gpu_fault_memory_adapter.sv'),
    ]:
        shutil.copyfile(ROOT / src, boundary / dst)
    artifacts = {p.name: sha(p) for p in boundary.iterdir() if p.is_file()}
    receipt = {
        'status': 'GPU_FINAL_RECONSTRUCTED_BOUNDARY',
        'boundary_complete': True,
        'artifacts': artifacts,
        'configs': CONFIGS,
        'features': features,
        'vendor': str(VENDOR),
        'vendor_vx_fdivsqrt_sha256': '15c12fd00e9fabd8abde8361aead816b3ed358625d4d2ef4cf065f449889713f',
        'vendor_vx_multiplier_sha256': '2262edce9571335796e973d6b68e5d3edd7d88e40abf139f6e7e5fe77ae6ec36',
        'note': ('Reconstructed release-equivalent mapped boundary: pinned vendor source with '
                 'FPU sign-cut/initial-difference (57-cycle), signed33 multiplier cut, SRAM '
                 'idle-read hold, icache latency 3, FMA split/perf delta, fault adapters. '
                 'The earlier boundary-icache-timing copy lacks the first three patches and '
                 'is not source-equivalent to the frozen routed netlist.'),
    }
    (boundary / 'completion.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'boundary': str(boundary), 'project_banked_sha256': artifacts['project-banked.v'],
                      'features': features}, indent=2), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
