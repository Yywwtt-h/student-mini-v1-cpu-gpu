#!/usr/bin/env python3
import re, subprocess, shlex, sys
p = '/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/49ccc2c42ecf09d67d671dbb776f39fa457296729aa3c89025768a175e339d89/library.log'
lines = open(p, errors='replace').read().splitlines()
cmd = None
for ln in lines:
    if ln.startswith('ccache g++ ') and 'librtlsim.so' in ln and 'softfloat.a' in ln:
        cmd = ln
print('found', bool(cmd), len(cmd or ''))
cmd = cmd.replace('ccache g++ ', 'g++ ', 1)
cmd = re.sub(r'-o \S*librtlsim\.so', '-o /tmp/out.so', cmd)
print(cmd[:300])
r = subprocess.run(cmd, shell=True, cwd='/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/49ccc2c42ecf09d67d671dbb776f39fa457296729aa3c89025768a175e339d89/vortex-build/sw/runtime/librtlsim.so.obj_dir')
print('rc', r.returncode)
