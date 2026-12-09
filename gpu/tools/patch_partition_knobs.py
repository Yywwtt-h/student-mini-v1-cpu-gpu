#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_partition_stage.py')
s = p.read_text()
old = "    key = hashlib.sha256(json.dumps(dict(bindings=bindings, split=split), sort_keys=True).encode()).hexdigest()"
new = ("    knobs = {k: os.environ.get(k) for k in ('STUDENT_MINI_CRIT_THR', 'STUDENT_MINI_CONE_THR',\n"
       "                                            'STUDENT_MINI_MAX_NET_FANOUT', 'STUDENT_MINI_FEEDTHROUGH_PASSES')}\n"
       "    key = hashlib.sha256(json.dumps(dict(bindings=bindings, split=split, knobs=knobs), sort_keys=True).encode()).hexdigest()")
if old not in s:
    raise SystemExit('key line not found')
s = s.replace(old, new, 1)
old = "    result = dict(status='HOLD', bindings=bindings, split=split,"
new = "    result = dict(status='HOLD', bindings=bindings, split=split, knobs=knobs,"
if old not in s:
    raise SystemExit('result line not found')
s = s.replace(old, new, 1)
p.write_text(s)
print('patched partition stage key with env knobs')
