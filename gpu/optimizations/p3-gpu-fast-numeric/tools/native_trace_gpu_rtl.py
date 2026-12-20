#!/usr/bin/env python3
"""Run the Native Nano GPU kernel on mapped-core Vortex RTL with port tracing.

This is the activity-trace variant of native_run_gpu_rtl.py: the build swaps
the simulation bridge for tests/rtl/student_mini_gpu_fault_bridge_trace.sv,
initialises all Verilator state to zero, and calls final() before teardown so
the recorded DUT port trace closes with an E line.  The trace has the same
vortex_physical_top port layout as the operator gate replay and can therefore
be replayed bit-for-bit on the routed gate netlist with gatesim.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path('/home/ywt/gpu-resignoff/sources')
sys.path.insert(0, str(ROOT))
from scripts.student_mini import sha
from scripts.run_student_mini_gpu_platform_rtl import (
    status_processor, connect_fault_shim, environment, execute, LOCAL,
)
from scripts.run_student_mini_gpu_physical_replay import overlay_directory
from scripts.student_mini_gpu_physical_replay_sources import (
    rename_modules, timing_processor, quiet_macro, overlay_configure,
)
from scripts.student_mini_gpu_constant_calls import lower_scheduler_constants
from scripts.student_mini_gpu_host_handshake import drain_read_response
from scripts.assemble_student_mini_gpu_counters import PERF


def local_paths():
    out = []
    for p in LOCAL:
        if p == 'tests/rtl/student_mini_gpu_fault_bridge.sv':
            out.append(ROOT / 'tests/rtl/student_mini_gpu_fault_bridge_trace.sv')
        else:
            out.append(ROOT / p)
    return out


def build(args):
    boundary = args.boundary.resolve()
    functional = args.functional.resolve()
    image_dir = args.image_dir.resolve()
    image_bin = image_dir / 'image.bin'
    completed = json.loads((boundary / 'completion.json').read_text())
    project = boundary / 'project-banked.v'
    if completed['artifacts'].get(project.name) != sha(project):
        raise ValueError('mapped RTL changed')
    manifest = json.loads((functional / 'manifest.json').read_text())
    staged_path = ROOT / 'grading/evidence/vortex-physical/staged-openram-banked-manifest.json'
    staged = json.loads(staged_path.read_text())
    models = [Path(row['path']) for macro in staged['macros']
              for name, row in macro['artifacts'].items() if name.endswith('.v')]
    local = local_paths()
    paths = [Path(__file__), boundary / 'completion.json', project, staged_path, *models,
             functional / 'manifest.json', functional / 'native_nano.cu',
             functional / 'device_compat.cc', functional / 'common.h', functional / 'Makefile',
             image_dir / 'manifest.json', image_bin, image_dir / 'student_mini_native_image.h',
             ROOT / 'tests/rtl/student_mini_gpu_fault_bridge.sv',
             *local]
    bindings = {str(p): sha(p) for p in paths}
    key = hashlib.sha256(json.dumps(bindings, sort_keys=True).encode()).hexdigest()
    work = args.out_root.resolve() / key
    work.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    plan = dict(status='HOLD', bindings=bindings, boundary=str(boundary),
                functional=str(functional), image_directory=str(image_dir),
                clock_period_ns=10, port_trace=True)
    (work / 'inputs.json').write_text(json.dumps(plan, indent=2) + '\n')
    overlay = work / 'source'
    source = Path('/home/ywt/src/vortex')
    overlay_directory(source, overlay, {'sim', 'configure'})
    (overlay / 'configure').write_text(overlay_configure((source / 'configure').read_text()))
    (overlay / 'configure').chmod(0o755)
    overlay_directory(source / 'sim', overlay / 'sim', {'rtlsim'})
    private = overlay / 'sim/rtlsim'
    overlay_directory(source / 'sim/rtlsim', private, {'Makefile', 'processor.cpp', 'rtlsim_shim.sv'})
    transformed, mapping = rename_modules(lower_scheduler_constants(project.read_text()))
    (private / 'physical-project.v').write_text(transformed)
    top, _ = rename_modules((ROOT / LOCAL[0]).read_text(), mapping)
    (private / 'physical-top.sv').write_text(top)
    processor = status_processor(drain_read_response(timing_processor((source / 'sim/rtlsim/processor.cpp').read_text())))
    if processor.count('#define VERILATOR_RESET_VALUE 2') != 1:
        raise ValueError('rtlsim reset-value seam changed')
    if processor.count('    delete device_;\n') != 1:
        raise ValueError('rtlsim teardown seam changed')
    processor = processor.replace('#define VERILATOR_RESET_VALUE 2', '#define VERILATOR_RESET_VALUE 0')
    processor = processor.replace('    delete device_;\n', '    device_->final();\n    delete device_;\n')
    (private / 'processor.cpp').write_text(processor)
    (private / 'rtlsim_shim.sv').write_text(connect_fault_shim((source / 'sim/rtlsim/rtlsim_shim.sv').read_text()))
    extra = [private / 'physical-project.v', private / 'physical-top.sv', *local[1:]]
    for model in models:
        output = private / model.name
        output.write_text(quiet_macro(model.read_text()))
        extra.append(output)
    makefile = (source / 'sim/rtlsim/Makefile').read_text()
    makefile += ('\n# Whole-platform GPU RTL (mapped core + bus-fault adapters) with port recorder.\n'
                 'VL_FLAGS += --timing --timescale-override 1ns/1ps ' + ' '.join(map(str, extra)) +
                 '\nCXXFLAGS := $(filter-out -std=c++17,$(CXXFLAGS)) -std=c++20\n')
    (private / 'Makefile').write_text(makefile)
    for name in ('native_nano.cu', 'device_compat.cc', 'common.h'):
        shutil.copy2(functional / name, work / name)
    native_make = (functional / 'Makefile').read_text().replace(str(functional), str(work))
    native_make += ('\nHIPCC_FLAGS += -isystem /usr/include/c++/15 '
                    '-isystem /usr/include/x86_64-linux-gnu/c++/15 '
                    '-L/usr/lib/gcc/x86_64-linux-gnu/15\n')
    (work / 'Makefile').write_text(native_make)
    env = environment()
    buildroot = work / 'vortex-build'
    buildroot.mkdir()
    steps = [
        ('configure', [str(overlay / 'configure'), '--xlen=32', '--tooldir=/home/ywt/tools/vortex-tools',
                       '--osversion=ubuntu/focal', '--prefix=' + str(work / 'install')], buildroot, 300),
        ('kernel', ['make', '-j2', '-C', str(buildroot / 'sw/kernel'),
                    'CONFIGS=-DVX_CFG_FPU_TYPE=STD -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4',
                    'THREADS=2'], work, 900),
        ('compile', ['make', '-j2', '-C', str(work), 'all', 'PERF=1', 'THREADS=2'], work, 1800),
        ('library', ['make', '-j2', '-C', str(work), 'run-rtlsim', 'PERF=1', 'THREADS=2',
                     f'OPTS={image_bin}'], work, 7200),
    ]
    result = dict(plan, stages=[])
    try:
        for name, command, cwd, timeout in steps:
            (work / 'heartbeat.json').write_text(json.dumps(dict(stage=name.upper(), elapsed_seconds=time.monotonic() - started)) + '\n')
            then = time.monotonic()
            code = execute(command, work / (name + '.log'), cwd, timeout, dict(env, VORTEX_PROFILING='0'))
            stage = dict(stage=name, exit_code=code, seconds=time.monotonic() - then)
            if name == 'library' and code != 0:
                # The tracer closes the port-trace in final(); the Verilator
                # destructor can still segfault after the complete transcript
                # and E line (same known teardown behavior as the operator
                # activity-trace wrapper).  Accept only a complete transcript.
                log_text = (work / 'library.log').read_text(errors='replace')
                trace_path = work / 'port-trace.txt'
                trace_end = trace_path.read_text(errors='replace').splitlines()[-1] if trace_path.is_file() else ''
                if ('STUDENT_NATIVE_GPU_COMPLETE ' in log_text and trace_end.startswith('E ')):
                    stage['teardown_exit_code'] = code
                    stage['teardown_tolerated'] = True
                    code = 0
            result['stages'].append(stage)
            if code != 0:
                raise RuntimeError(f'{name} failed ({code})')
        dry = subprocess.run(['make', '-n', '-C', str(work), 'run-rtlsim', 'PERF=1', 'THREADS=2', 'OPTS=@OPTS@'],
                             cwd=work, env=env, capture_output=True, text=True, check=True).stdout
        lines = [line for line in dry.splitlines() if 'VORTEX_DRIVER=rtlsim' in line and '@OPTS@' in line]
        if len(lines) != 1:
            raise ValueError('cannot capture native run command')
        (work / 'run-command.sh').write_text(lines[0] + '\n')
        result['artifacts'] = {p.relative_to(work).as_posix(): sha(p) for p in
                               [*work.glob('*.log'), work / 'run-command.sh', work / 'native_nano']}
        result.update(status='NATIVE_GPU_TRACE_RTL_BUILD_STAGE_PASS',
                      reason='Native Nano GPU mapped-core RTL with port recorder built')
    except Exception as error:
        result['reason'] = f'{type(error).__name__}: {error}'
    result['elapsed_seconds'] = time.monotonic() - started
    (work / 'build.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(work=str(work), status=result['status'], reason=result['reason'])), flush=True)
    return 0 if result['status'] == 'NATIVE_GPU_TRACE_RTL_BUILD_STAGE_PASS' else 1


def run(args):
    work = args.work.resolve()
    built = json.loads((work / 'build.json').read_text())
    if built['status'] != 'NATIVE_GPU_TRACE_RTL_BUILD_STAGE_PASS':
        raise ValueError('build did not pass')
    image_dir = args.image_dir.resolve()
    image_bin = image_dir / 'image.bin'
    tag = args.tag or image_dir.name[:8]
    folder = work / 'runs' / tag
    folder.mkdir(parents=True, exist_ok=False)
    command = (work / 'run-command.sh').read_text().strip()
    command = command.replace('@OPTS@', shlex.quote(str(image_bin)))
    command = command.replace('./native_nano', shlex.quote(str(work / 'native_nano')))
    env = environment()
    then = time.monotonic()
    code = execute(['bash', '-c', command], folder / 'transcript.log', folder, 7200, dict(env, VORTEX_PROFILING='0'))
    text = (folder / 'transcript.log').read_text(errors='replace')
    lines = text.splitlines()
    perf = [PERF.fullmatch(line).groups() for line in lines if PERF.fullmatch(line)]
    complete_line = [line for line in lines if line.startswith('STUDENT_NATIVE_GPU_COMPLETE ')]
    tokens = []
    token_lines = [line for line in lines if line.startswith('STUDENT_NATIVE_TOKEN ')]
    for line in token_lines:
        m = re.search(r'\btoken=(\d+)', line)
        if m:
            tokens.append(int(m.group(1)))
    golden = json.loads((image_dir / 'host-golden.json').read_text(encoding='utf-8'))
    trace_path = folder / 'port-trace.txt'
    if trace_path.is_file():
        data = trace_path.read_bytes()
        trace_lines = data.decode('utf-8', 'replace').splitlines()
        end_line = trace_lines[-1] if trace_lines else ''
        trace_info = dict(port_trace='port-trace.txt', port_trace_sha256=hashlib.sha256(data).hexdigest(),
                          port_trace_bytes=len(data), port_trace_lines=len(trace_lines),
                          port_trace_end=end_line, port_trace_end_ok=end_line.startswith('E '))
    else:
        trace_info = dict(port_trace=None, port_trace_end_ok=False)
    # The recorder closes the trace in final(); the Verilator destructor can
    # still segfault after the complete transcript and E line.
    teardown_ok = (code != 0 and len(complete_line) == 1 and len(tokens) > 0
                   and trace_info.get('port_trace_end_ok'))
    if teardown_ok:
        value_exit_code = code
        code = 0
    else:
        value_exit_code = code
    complete = (code == 0 and len(complete_line) == 1 and len(perf) == 1 and len(tokens) > 0)
    value = dict(tag=tag, image_directory=str(image_dir), complete=complete, exit_code=value_exit_code,
                 teardown_tolerated=teardown_ok,
                 seconds=time.monotonic() - then, transcript_sha256=sha(folder / 'transcript.log'),
                 tokens=tokens, golden_tokens=golden.get('tokens'), tokens_match=(tokens == golden.get('tokens')),
                 native_token_lines=token_lines, complete_line=complete_line[-1] if complete_line else None)
    if len(perf) == 1:
        value.update(instructions=int(perf[0][0]), cycles=int(perf[0][1]))
    value.update(trace_info)
    (folder / 'record.json').write_text(json.dumps(value) + '\n')
    print(json.dumps({k: value.get(k) for k in ('tag', 'complete', 'tokens_match', 'instructions', 'cycles',
                                                'port_trace_bytes', 'port_trace_end_ok',
                                                'teardown_tolerated')}), flush=True)
    return 0 if complete and value.get('tokens_match') and value.get('port_trace_end_ok') else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='phase', required=True)
    b = sub.add_parser('build')
    b.add_argument('--boundary', type=Path, required=True)
    b.add_argument('--functional', type=Path, required=True)
    b.add_argument('--image-dir', type=Path, required=True)
    b.add_argument('--out-root', type=Path, default=Path('/home/ywt/gpu-resignoff/native-gpu-trace'))
    r = sub.add_parser('run')
    r.add_argument('--work', type=Path, required=True)
    r.add_argument('--image-dir', type=Path, required=True)
    r.add_argument('--tag', default='')
    args = ap.parse_args()
    return build(args) if args.phase == 'build' else run(args)


if __name__ == '__main__':
    raise SystemExit(main())
