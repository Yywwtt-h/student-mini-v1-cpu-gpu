import ctypes as ct
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
from enum import IntEnum
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
ROOT = Path(os.environ.get('COURSE_ROOT', PROJECT / 'sources')).resolve()
sys.path[:0] = [str(ROOT), str(ROOT / 'shared/python')]

# The minimal delivery omits deepseek_v32.py; litex_contract only needs Status.
stub = types.ModuleType('soc_ai_labs.deepseek_v32')
class Status(IntEnum):
    OK = 0
stub.Status = Status
sys.modules['soc_ai_labs.deepseek_v32'] = stub

from soc_ai_labs.student_mini_nano_runtime import MiniNanoRuntime

WORK = ROOT / 'build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572'
TENSORS = ['embedding', 'lm_head', 'final_norm', 'attention_norm', 'moe_norm',
    'attention_q_nope', 'attention_q_pe', 'attention_index_q', 'attention_ckv',
    'attention_kpe', 'attention_index_k', 'attention_out', 'router', 'gate', 'up',
    'down', 'shared_gate', 'shared_up', 'shared_down']

class Model(ct.Structure):
    _fields_ = [('weight', ct.POINTER(ct.c_int8) * 19), ('scale', ct.c_float * 19)]

class Workspace(ct.Structure):
    _fields_ = [(name, (ct.c_float * width) * 32) for name, width in
                [('cache', 12), ('index_cache', 8), ('hidden', 16), ('normalized', 16),
                 ('queries', 12), ('index_queries', 8)]] + [
                (name, (ct.c_int8 * width) * 32) for name, width in
                [('ki', 12), ('iki', 8), ('qi', 12), ('iqi', 8)]] + [
                ('attended', (ct.c_uint16 * 8) * 32)]

class Result(ct.Structure):
    _fields_ = [('count', ct.c_uint), ('p1_calls', ct.c_uint), ('p2_calls', ct.c_uint),
                ('p3_calls', ct.c_uint), ('tokens', ct.c_uint32 * 12),
                ('final_hidden', (ct.c_uint16 * 16) * 12),
                ('logits', (ct.c_uint16 * 256) * 12),
                ('workspace', Workspace)]

def bf_bits(value):
    return (np.asarray(value, dtype=np.float32).view(np.uint32) >> 16).astype(np.uint16).tolist()

def main():
    out = Path(os.environ.get('P3_WORK', Path(tempfile.gettempdir()) / 'p3-fast-preflight'))
    out.mkdir(parents=True, exist_ok=True)
    lib = out / 'runtime.so'
    gcc = shutil.which('gcc')
    if not gcc:
        raise SystemExit('gcc is required (run inside WSL/Linux)')
    cmd = [gcc, '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror',
           '-ffp-contract=off', '-fno-fast-math', '-shared', '-fPIC',
           str(ROOT / 'software/student_mini_native_nano.c'),
           str(ROOT / 'software/operator_scalar.c'), '-o', str(lib)]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=60)
    library = ct.CDLL(str(lib))
    fn = library.mini_native_generate
    fn.argtypes = [ct.POINTER(Model), ct.POINTER(ct.c_uint32), ct.c_uint, ct.c_void_p,
                   ct.POINTER(Result)]
    fn.restype = ct.c_int
    inputs = json.loads((WORK / 'inputs.json').read_text(encoding='utf-8'))
    tok = inputs['tokenizer']['characters']
    runtime = MiniNanoRuntime.from_npz(WORK / 'ptq.npz')
    model = Model()
    for i, name in enumerate(TENSORS):
        model.weight[i] = runtime.arrays[name].ctypes.data_as(ct.POINTER(ct.c_int8))
        model.scale[i] = runtime.scales[name]
    records = []
    ok = True
    for row in inputs['dataset']['test']:
        q = row['question']
        prompt = [1, 2] + [tok.get(c, 5) for c in q] + [3]
        result = Result()
        status = fn(ct.byref(model), (ct.c_uint32 * len(prompt))(*prompt),
                    len(prompt), None, ct.byref(result))
        if status:
            raise SystemExit('C inference failed ' + str(status))
        expected, hidden, logits = [], [], []
        scores = runtime.prefill(prompt)
        for step in range(12):
            token = int(np.argmax(scores))
            expected.append(token)
            hidden.append(bf_bits(runtime.current_hidden()))
            logits.append(bf_bits(scores))
            if token == 4:
                break
            if step < 11:
                scores = runtime.decode(token)
        actual = list(result.tokens)[:result.count]
        actual_hidden = [list(x) for x in result.final_hidden][:result.count]
        actual_logits = [list(x) for x in result.logits][:result.count]
        match = actual == expected and actual_hidden == hidden and actual_logits == logits
        ok &= match
        records.append(dict(question=q, tokens=actual, match=match))
        print(json.dumps(dict(question=q, tokens=actual, match=match), ensure_ascii=True), flush=True)
    (out / 'report.json').write_text(
        json.dumps(dict(status='PASS' if ok else 'FAIL', records=records),
                   ensure_ascii=False, indent=2), encoding='utf-8')
    print('RESULT', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
