#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_partition_stage.py')
s = p.read_text()
old = "        code = subprocess.call([str(OPENROAD), '-exit', '-no_splash', str(tcl)],\n                               env=env, stdout=f, stderr=subprocess.STDOUT)"
new = "        code = subprocess.call(['stdbuf', '-oL', '-eL', str(OPENROAD), '-exit', '-no_splash', str(tcl)],\n                               env=env, stdout=f, stderr=subprocess.STDOUT)"
if old not in s:
    raise SystemExit('call block not found')
p.write_text(s.replace(old, new))
print('patched partition stage to line-buffer the tcl stdout')
