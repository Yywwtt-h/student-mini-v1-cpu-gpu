#!/usr/bin/env python3
"""Host equivalence test: baseline native Nano C vs GPU-device fast expert."""
import ctypes as ct
import json
import struct
import sys
from pathlib import Path
import numpy as np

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
                [('ki', 12), ('iki', 8), ('qi', 12), ('iqi', 8)]] + [('attended', (ct.c_uint16 * 8) * 32)]


class Result(ct.Structure):
    _fields_ = [('count', ct.c_uint), ('p1_calls', ct.c_uint), ('p2_calls', ct.c_uint),
                ('p3_calls', ct.c_uint), ('tokens', ct.c_uint32 * 12),
                ('final_hidden', (ct.c_uint16 * 16) * 12), ('logits', (ct.c_uint16 * 256) * 12),
                ('workspace', Workspace)]


def load_fn(path):
    lib = ct.CDLL(str(path))
    fn = lib.mini_native_generate
    fn.argtypes = [ct.POINTER(Model), ct.POINTER(ct.c_uint32), ct.c_uint, ct.c_void_p, ct.POINTER(Result)]
    fn.restype = ct.c_int
    return fn


def main():
    root = Path('/home/ywt/gpu-resignoff/sources')
    base = load_fn(sys.argv[1])
    fast = load_fn(sys.argv[2])
    npz = np.load(root / 'build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/ptq.npz')
    arrays = {}
    for name in TENSORS:
        arrays[name] = np.ascontiguousarray(npz[name].reshape(-1), dtype=np.int8)
    images = sorted((root / 'build/student-mini/selected-native-image').iterdir())
    tests = 0
    failures = 0
    rng = np.random.default_rng(12345)
    for image_dir in images:
        manifest = json.loads((image_dir / 'manifest.json').read_text())
        image = (image_dir / 'image.bin').read_bytes()
        scales = list(struct.unpack_from('<19f', image, 13824))
        prompt = manifest['prompt_tokens']
        scale_index = manifest['scale_index']
        for variant in range(101):
            model = Model()
            for i, name in enumerate(TENSORS):
                model.weight[i] = arrays[name].ctypes.data_as(ct.POINTER(ct.c_int8))
                model.scale[i] = scales[scale_index[name]]
            if variant:
                for i in range(19):
                    e = int(rng.integers(111, 144))
                    m = int(rng.integers(0, 1 << 23))
                    model.scale[i] = struct.unpack('<f', struct.pack('<I', (e << 23) | m))[0]
            a, b = Result(), Result()
            prompt_arr = (ct.c_uint32 * len(prompt))(*prompt)
            sa = base(ct.byref(model), prompt_arr, len(prompt), None, ct.byref(a))
            sb = fast(ct.byref(model), prompt_arr, len(prompt), None, ct.byref(b))
            tests += 1
            if sa != sb or bytes(a) != bytes(b):
                failures += 1
                if failures < 5:
                    print('MISMATCH', image_dir.name, manifest['question'], 'variant', variant, 'status', sa, sb,
                          'tokens', list(a.tokens)[:a.count], list(b.tokens)[:b.count])
    print(json.dumps(dict(tests=tests, failures=failures, status='PASS' if not failures else 'FAIL')))
    return 0 if not failures else 1


if __name__ == '__main__':
    raise SystemExit(main())
