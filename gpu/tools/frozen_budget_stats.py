#!/usr/bin/env python3
import re, pathlib, statistics
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/assets/physical/partition/q0_LL/constraint.sdc')
s = p.read_text()
vals = [float(m) for m in re.findall(r'^set_(?:input|output)_delay\s+([0-9.]+)', s, re.M)]
inputs = [float(m) for m in re.findall(r'^set_input_delay\s+([0-9.]+)', s, re.M)]
outputs = [float(m) for m in re.findall(r'^set_output_delay\s+([0-9.]+)', s, re.M)]
def stat(name, v):
    if not v:
        print(name, 'none'); return
    v2 = sorted(v)
    print(f'{name}: n={len(v)} min={v2[0]:.3f} p10={v2[len(v2)//10]:.3f} med={statistics.median(v2):.3f} p90={v2[9*len(v2)//10]:.3f} max={v2[-1]:.3f}')
stat('inputs', inputs); stat('outputs', outputs)
print('clocks:', re.findall(r'^create_clock[^\n]*', s, re.M)[:4])
print('io_clock latency:', re.findall(r'^set_clock_latency[^\n]*', s, re.M)[:3])
