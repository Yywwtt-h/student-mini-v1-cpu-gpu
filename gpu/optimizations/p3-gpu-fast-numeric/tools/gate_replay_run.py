import sys, time, subprocess, json
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
sys.path.insert(0,str(ROOT))
from scripts.student_mini_gate_power import trace_layout, write_qualifiers, gpu_rule, reset_release_cycle
trace=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
begin=reset_release_cycle(trace,'rst_ni')
qual=out/'qualify.txt'
write_qualifiers(qual, trace_layout(trace), gpu_rule)
cmd=['/home/ywt/gpu-resignoff/gate-replay/gatesim',
     '/home/ywt/gpu-resignoff/gate-replay/program/program.txt',
     '/home/ywt/gpu-resignoff/gate-replay/program/saifmap.txt',
     str(trace), str(out), '--begin', str(begin), '--qualify', str(qual),
     '--check-from', str(begin), '--mismatch-log', '20']
print('begin',begin,'cmd',' '.join(cmd), flush=True)
then=time.time()
with (out/'gatesim.log').open('w') as log:
    code=subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
print('exit',code,'seconds',round(time.time()-then,2))
print((out/'gatesim.log').read_text()[-2000:])
g=out/'gatesim.json'
if g.is_file():
    j=json.loads(g.read_text())
    print({k:v for k,v in j.items() if k!='windows'})
