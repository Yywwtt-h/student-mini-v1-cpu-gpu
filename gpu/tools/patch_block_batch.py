#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_block_run.py')
s = p.read_text()
old = "    base = ['make', '-C', str(FLOW), f'DESIGN_CONFIG={run_config}', f'FLOW_VARIANT={variant}', 'NUM_CORES=2',"
new = ("    batch = os.environ.get('STUDENT_MINI_BLOCK_DRT_BATCH', '64')\n"
       "    base = ['make', '-C', str(FLOW), f'DESIGN_CONFIG={run_config}', f'FLOW_VARIANT={variant}', 'NUM_CORES=2',")
if old not in s:
    raise SystemExit('base line not found')
s = s.replace(old, new, 1)
old = "stderr=subprocess.STDOUT, env={**os.environ, 'STUDENT_MINI_DRT_BATCH_SIZE': '64'})"
new = "stderr=subprocess.STDOUT, env={**os.environ, 'STUDENT_MINI_DRT_BATCH_SIZE': batch})"
if old not in s:
    raise SystemExit('env line not found')
s = s.replace(old, new, 1)
p.write_text(s)
print('patched block runner DRT batch env')
