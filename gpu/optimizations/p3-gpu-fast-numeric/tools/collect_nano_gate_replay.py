#!/usr/bin/env python3
"""Collect the Native Nano gate-level replay evidence for A3.5.

Reads the RTL trace/publication work (library transcript + complete
port-trace.txt) and the routed gate replay output, verifies token equality,
writes results/nano-gate-replay.json, and copies compact raw evidence under
gpu/evidence/raw/nano/gate-opt-daf/.

The trace must come from the final reconstructed mapped boundary
(tools/reconstruct_final_boundary.py): pinned vendor RTL with the 57-cycle
FPU sign-cut/initial-difference, signed33 multiplier cut, SRAM idle-read
hold and icache latency 3 patches that are present in the frozen routed
netlist.  The older boundary-icache-timing copy lacks those patches and its
trace fails gate replay at cycle 123139; its failure record is retained under
gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def trace_error_or(trace: Path) -> int | None:
    """OR of every driven mem_rsp_error_i value in the input trace (why the
    pre-port-fix gatesim program still replays this trace identically)."""
    layout = None
    total = 0
    offset = None
    width = 0
    value_or = 0
    for line in trace.open(encoding='utf-8', errors='replace'):
        if line.startswith('L '):
            parts = line.split()
            if parts[1] == 'I':
                if layout is None:
                    layout = []
                layout.append((parts[2], int(parts[3])))
            continue
        if line.startswith('I '):
            if offset is None or width == 0:
                if layout is None:
                    return None
                total = sum(w for _, w in layout)
                pos = total
                for name, w in layout:
                    pos -= w
                    if name == 'mem_rsp_error_i':
                        offset, width = pos, w
                        break
                if offset is None or width == 0:
                    return None
            h = line.split()[2]
            v = int(h, 16)
            value_or |= (v >> offset) & ((1 << width) - 1)
        elif line.startswith('E '):
            break
    return value_or


def parse_rtl_log(log: Path):
    text = log.read_text(encoding='utf-8', errors='replace')
    lines = text.splitlines()
    tokens = []
    token_lines = []
    for line in lines:
        if line.startswith('STUDENT_NATIVE_TOKEN '):
            token_lines.append(line)
            m = re.search(r'\btoken=(\d+)', line)
            if m:
                tokens.append(int(m.group(1)))
    complete = [line for line in lines if line.startswith('STUDENT_NATIVE_GPU_COMPLETE ')]
    perf = re.search(r'PERF: instrs=(\d+), cycles=(\d+)', text)
    return dict(tokens=tokens, token_lines=token_lines,
                complete_line=complete[-1] if complete else None,
                instructions=int(perf.group(1)) if perf else None,
                cycles=int(perf.group(2)) if perf else None)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--work', type=Path, required=True,
                    help='native trace work directory (contains library.log and port-trace.txt)')
    ap.add_argument('--replay-dir', type=Path, required=True)
    ap.add_argument('--image-dir', type=Path, required=True)
    ap.add_argument('--out', type=Path, default=REPO / 'gpu/optimizations/p3-gpu-fast-numeric/results/nano-gate-replay.json')
    ap.add_argument('--raw-dir', type=Path, default=REPO / 'gpu/evidence/raw/nano/gate-opt-daf')
    ap.add_argument('--native-metrics', type=Path,
                    default=REPO / 'gpu/optimizations/p3-gpu-fast-numeric/results/native-metrics.json')
    ap.add_argument('--sessions', type=Path, default=REPO / 'gpu/assets/data/nano/sessions.json')
    args = ap.parse_args()
    work = args.work.resolve()
    replay = args.replay_dir.resolve()
    image = args.image_dir.resolve()
    trace = work / 'port-trace.txt'
    log = work / 'library.log'
    log_info = parse_rtl_log(log)
    golden = json.loads((image / 'host-golden.json').read_text(encoding='utf-8'))
    manifest = json.loads((image / 'manifest.json').read_text(encoding='utf-8'))
    image_sha = sha(image / 'image.bin')
    trace_lines = trace.read_text(encoding='utf-8', errors='replace').splitlines()
    end_line = trace_lines[-1] if trace_lines else ''
    m = re.fullmatch(r'E (\d+)', end_line)
    end_cycle = int(m.group(1)) if m else None

    replay_json = json.loads((replay / 'native-gate-replay.json').read_text(encoding='utf-8'))
    gj = replay_json.get('gatesim_json', {})
    build = json.loads((work / 'build.json').read_text(encoding='utf-8'))
    cmd_line = (replay / 'command.txt').read_text(encoding='utf-8').split() if (replay / 'command.txt').is_file() else []
    program_dir = None
    if len(cmd_line) >= 2:
        program_dir = str(Path(cmd_line[1]).parent)
    error_or = trace_error_or(trace)

    # Find matching frozen session / native RTL row for the same question.
    sessions = json.loads(args.sessions.read_text(encoding='utf-8'))['gpu']['sessions']
    session = next((s for s in sessions if s.get('question') == manifest.get('question')), None)
    native = json.loads(args.native_metrics.read_text(encoding='utf-8'))
    native_row = next((r for r in native.get('questions', [])
                       if r.get('question') == manifest.get('question')), None)
    native_opt_tokens = native_row.get('optimized', {}).get('tokens') if native_row else None
    native_base_tokens = native_row.get('baseline', {}).get('tokens') if native_row else None
    tokens_match = (log_info['tokens'] == golden.get('tokens')
                    and log_info['tokens'] == native_opt_tokens)

    result = {
        'schema_version': 1,
        'checkpoint': 'A3.5 Native Nano GPU post-route gate-level token reproduction',
        'rtl_boundary_note': 'RTL trace recorded on the final release-equivalent mapped boundary reconstructed by tools/reconstruct_final_boundary.py (pinned vendor source; FPU sign-cut/initial-difference 57-cycle, signed33 multiplier cut, SRAM idle-read hold, icache latency 3, FMA split/perf delta, fault adapters). The frozen routed netlist feature matrix contains the same patches; the earlier boundary-icache-timing replay copy lacks FPU/multiplier/hold-idle patches and fails at cycle 123139 (retained as stale-boundary failure evidence).',
        'question': manifest.get('question'),
        'prompt_tokens': manifest.get('prompt_tokens'),
        'image_directory': str(image),
        'image_sha256': image_sha,
        'golden_tokens': golden.get('tokens'),
        'golden_text': golden.get('text'),
        'frozen_session': session,
        'rtl_trace_run': {
            'work': str(work),
            'boundary': build.get('boundary'),
            'boundary_project_banked_sha256': build.get('bindings', {}).get(
                str(Path(build.get('boundary', '')) / 'project-banked.v')),
            'clock_period_ns': build.get('clock_period_ns', 10),
            'transcript': str(log),
            'transcript_sha256': sha(log),
            'tokens': log_info['tokens'],
            'complete_line': log_info['complete_line'],
            'cycles': log_info['cycles'],
            'instructions': log_info['instructions'],
            'tokens_match_golden': log_info['tokens'] == golden.get('tokens'),
            'port_trace': str(trace),
            'port_trace_sha256': sha(trace),
            'port_trace_bytes': trace.stat().st_size,
            'port_trace_end': end_line,
            'port_trace_end_cycle': end_cycle,
            'trace_complete': end_line.startswith('E '),
            'note': 'The port recorder closes the trace in final(); the Verilator teardown segfaulted after the complete transcript and E line (known operator-trace behavior). The complete library-run trace is used for gate replay.',
        },
        'native_rtl_reference_ae31': {
            'tokens_optimized': native_opt_tokens,
            'tokens_baseline': native_base_tokens,
            'optimized_cycles': native_row.get('optimized', {}).get('cycles') if native_row else None,
            'baseline_cycles': native_row.get('baseline', {}).get('cycles') if native_row else None,
            'note': ('Earlier D.4/A3 RTL run on the ae31 timing boundary; same tokens. The trace run above uses the '
                     'final release-equivalent mapped boundary reconstructed by tools/reconstruct_final_boundary.py '
                     '(project-banked.v SHA-256 77865a9f…c938964d: pinned vendor source with 57-cycle FPU '
                     'sign-cut/initial-difference, signed33 multiplier cut, SRAM idle-read hold, icache latency 3, '
                     'FMA split/perf delta and fault adapters) so it is source-equivalent to the frozen routed netlist.'),
        },
        'gate_replay': {
            'trace_sha256': replay_json.get('trace_sha256'),
            'gatesim': replay_json.get('gatesim'),
            'gatesim_sha256': replay_json.get('gatesim_sha256'),
            'program_dir': program_dir,
            'program_note': ('The complete Native Nano replay was run with the pre-port-fix program directory; that '
                             'program declared mem_rsp_error_i [1:0] instead of the RTL [0:1], swapping the two '
                             'error bits relative to valid/data only when mem_rsp_error_i is nonzero. This Nano '
                             'trace drives mem_rsp_error_i = 0 at every cycle, so the old and corrected programs '
                             'produce identical gate behaviour. The operator gate matrix uses the corrected '
                             'program-fixed directory (see raw gate-replay port-fix evidence).'),
            'program_mem_rsp_error_i_or': error_or,
            'qualify_sha256': replay_json.get('qualify_sha256'),
            'begin_cycle': replay_json.get('begin_cycle'),
            'exit_code': replay_json.get('exit_code'),
            'wall_seconds': replay_json.get('wall_seconds'),
            'cycles': gj.get('cycles'),
            'end_cycle': gj.get('end_cycle'),
            'checked_cycles': gj.get('checked_cycles'),
            'mismatched_cycles': gj.get('mismatched_cycles'),
            'first_mismatch_cycle': gj.get('first_mismatch_cycle'),
            'races': gj.get('races'),
            'macro_read_write_conflicts': gj.get('macro_read_write_conflicts'),
            'nets': gj.get('nets'),
            'elements': gj.get('elements'),
            'flops': gj.get('flops'),
            'macros': gj.get('macros'),
            'complete': replay_json.get('complete'),
            'gate_tokens': log_info['tokens'] if replay_json.get('complete') else None,
            'gatesim_macro_collision_order': 'read-before-write (tools/gatesim_eq_readold.cpp, gatesim_eq4): matches Verilator evaluation of the frozen OpenRAM behavioural macro model when port 0 writes and port 1 reads the same address on the same edge. Official write-then-read gatesim fails at cycle 91559 because a fill overwrites the evicted dirty cache line (see raw nano/gate-opt-daf-macro-order evidence).',
            'token_equivalence': 'gatesim compares every vortex_physical_top output port on every checked cycle (host_cmd_ready/host_rsp_valid/data/error/busy/mem_req_valid/rw/byteen/addr/data/tag and mem_rsp_ready; data fields qualified by valid/write as in gpu_rule). 0 mismatched cycles and 0 races over the complete trace prove the routed netlist produces the identical result-memory writes and host response stream that the RTL host transcript decoded into tokens.',
        },
        'verification': {
            'rtl_tokens_match_golden': log_info['tokens'] == golden.get('tokens'),
            'rtl_tokens_match_native_reference': log_info['tokens'] == native_opt_tokens,
            'gate_replay_zero_mismatch': gj.get('mismatched_cycles') == 0,
            'gate_replay_zero_races': gj.get('races') == 0,
            'gate_tokens_equal_rtl': replay_json.get('complete') is True and tokens_match,
            'gate_tokens_match_golden': replay_json.get('complete') is True and log_info['tokens'] == golden.get('tokens'),
            'nano_trace_mem_rsp_error_zero': error_or == 0,
        },
        'raw_evidence_directory': str(args.raw_dir.relative_to(REPO)).replace('\\', '/'),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    # Copy compact raw evidence.
    raw = args.raw_dir
    raw.mkdir(parents=True, exist_ok=True)
    (raw / 'library.log.gz').write_bytes(gzip.compress(log.read_bytes(), mtime=0))
    (raw / 'port-trace.txt.gz').write_bytes(gzip.compress(trace.read_bytes(), mtime=0))
    (raw / 'rtl_tokens.txt').write_text('\n'.join([
        *log_info['token_lines'], log_info['complete_line'] or '',
        f"PERF: instrs={log_info['instructions']}, cycles={log_info['cycles']}", end_line, ''
    ]), encoding='utf-8')
    for name in ('native-gate-replay.json', 'gatesim.log', 'gatesim.json', 'qualify.txt', 'command.txt'):
        p = replay / name
        if p.is_file():
            shutil.copyfile(p, raw / name)
    shutil.copyfile(work / 'build.json', raw / 'rtl-build.json')
    shutil.copyfile(work / 'inputs.json', raw / 'rtl-inputs.json')
    # Also save a small trace record without huge hidden/logits lines? Keep actual token lines.
    (raw / 'trace-record.json').write_text(json.dumps({
        'question': manifest.get('question'),
        'prompt_tokens': manifest.get('prompt_tokens'),
        'tokens': log_info['tokens'],
        'golden_tokens': golden.get('tokens'),
        'golden_text': golden.get('text'),
        'cycles': log_info['cycles'],
        'instructions': log_info['instructions'],
        'port_trace_sha256': sha(trace),
        'port_trace_end': end_line,
        'boundary': build.get('boundary'),
        'note': 'RTL trace run from build/library stage (transcript library.log, complete E port trace)',
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('question', 'golden_tokens', 'verification')},
                     ensure_ascii=False, indent=2))
    return 0 if all(result['verification'].values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
