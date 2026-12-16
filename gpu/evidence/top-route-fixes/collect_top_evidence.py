import json, hashlib, re, os
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff')
FLOW=Path('/home/ywt/src/orfs-clean-aabf2a/flow')
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
info={}
for name,p in {
 'top_pre_grt_hook': ROOT/'sources/integration/student-mini/top_pre_grt_full_layers.tcl',
 'top_config': ROOT/'sources/build/student-mini/gpu-top-v1/config.mk',
 'top_io': ROOT/'sources/build/student-mini/gpu-top-v1/io.tcl',
 'openroad_bin': Path('/home/ywt/tools/openroad-install/bin/openroad'),
 'global_router_src': Path('/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/src/grt/src/GlobalRouter.cpp'),
}.items():
    info[name]={'path':str(p),'sha256':sha(p) if p.exists() else None,'size':p.stat().st_size if p.exists() else None}
# frozen top completion facts
fp=Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/assets/physical/top/completion.json')
fd=json.loads(fp.read_text())
info['frozen_top']={
 'die_area':fd['report_metrics']['finish__design__die__area'],
 'stdcell_count':fd['report_metrics']['finish__design__instance__count__stdcell'],
 'stage_seconds':fd['stage_seconds'],
 'route_metrics':fd['route_metrics'],
 'macro_audit':fd.get('macro_audit'),
}
# attempt summaries from logs
for tag,V,W in [
 ('attempt_pin_outside_die','student-mini-gpu-final-8293a1af5e76ce30','8293a1af5e76ce301e49ac7f9f35b2e018659b120d19615375a14c9b26b55eaa'),
 ('attempt_pin_edge_center','student-mini-gpu-final-812c3c1c64063ec9','812c3c1c64063ec9c4787a09be997b1e7d026ad539a6cf208b11371a353bf7df'),
 ('attempt_dddb_repair_design','student-mini-gpu-final-dddb6c68d87857cb','dddb6c68d87857cb6fe16752d63231227385b984d2b44f8bfa2e92b39ebf1c3a'),
 ('attempt_c0a_skip_incremental','student-mini-gpu-final-c0a31e7610e2dc57','c0a31e7610e2dc574fb349a21b529a3c6695f854da16f3e6234f33748ace28b5'),
 ('attempt_74c6_met5_guard_30iter','student-mini-gpu-final-74c69142e327a9a4','74c69142e327a9a4263e9f241fe53fc39c890253c932f42b200cb97f42463e1a'),
]:
    L=FLOW/'logs/sky130hd/vortex_physical_top'/V
    Wp=ROOT/'sources/build/student-mini/platform-physical'/W
    d={'variant':V,'work':str(Wp),'work_completion': (Wp/'completion.json').exists()}
    if d['work_completion']:
        c=json.loads((Wp/'completion.json').read_text())
        d['completion']={k:c.get(k) for k in ('status','reason','elapsed_seconds','detailed_route','route_drc_errors','make_exit_code')}
    logs={p.name:p for p in L.glob('5_2_route*.log')} if L.exists() else {}
    if logs:
        f=sorted(logs)[-1]
        txt=logs[f].read_text(errors='replace')
        d['drt_log']=str(logs[f])
        d['drt_numbers']=re.findall(r'(?:Completing \d+% with \d+ violations|ERROR DRT-\d+[^\n]*|Error:[^\n]*|Number of violations = \d+)',txt)[:10]
        d['drt_tail']='\n'.join(txt.splitlines()[-8:])
    gl=L/'5_1_grt.log'
    if gl.exists():
        t=gl.read_text(errors='replace')
        d['grt_seconds']=re.findall(r'Took ([\d.]+) seconds: global_route',t)[-1:] or []
        d['grt_finished_congestion']='GRT-0115' in t
    info[tag]=d
out=Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/top-route-attempts.json')
out.write_text(json.dumps(info,indent=2)+'\n')
print('wrote', out)
print(json.dumps(info,indent=2)[:4000])
