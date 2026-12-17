import hashlib, json, shutil, re
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
FLOW=Path('/home/ywt/src/orfs-clean-aabf2a/flow')
REPO=Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu')
W=ROOT/'build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738'
V='student-mini-gpu-final-794b653968028600'
R=FLOW/'results/sky130hd/vortex_physical_top'/V
L=FLOW/'logs/sky130hd/vortex_physical_top'/V
P=FLOW/'reports/sky130hd/vortex_physical_top'/V
STA=ROOT/'build/student-mini/top-real-v3'
EV=REPO/'gpu/evidence'
DST=EV/'fullchip-sta-v3'
DST.mkdir(parents=True, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()
# copy key small/medium evidence
for src,name in [(STA/'fullchip.rpt','fullchip.rpt'),(L/'6_report.json','6_report.json'),(L/'5_2_route.json','5_2_route.json'),(W/'audit.log','audit.log'),(W/'completion.json','completion.json')]:
    if src.exists(): shutil.copyfile(src,DST/name)
# parse completion/work reason
comp=json.loads((W/'completion.json').read_text())
rep=json.loads((L/'6_report.json').read_text())
rte=json.loads((L/'5_2_route.json').read_text())
audit=(W/'audit.log').read_text(errors='replace')
sta=(STA/'sta-real.log').read_text(errors='replace')
setup=re.search(r'STUDENT_MINI_FULLCHIP_SETUP\s+worst slack max (\S+)\s+tns max (\S+)',sta)
hold=re.search(r'STUDENT_MINI_FULLCHIP_HOLD\s+worst slack min (\S+)\s+tns min (\S+)',sta)
info=dict(
 schema_version=1,
 work=str(W), variant=V, result_directory=str(R), metrics_directory=str(L), reports_directory=str(P),
 top_layout=dict(die_um=10000.0, margin_um=151.64, channel_um=843.88,
   note='blocks moved to origins aligned to the 27.2 um met5 power-stripe grid; 2366 chip pins inside die (extra 262 in left-edge gap 6633.4..6988.36 um)'),
 completion={k:comp.get(k) for k in ('status','reason','elapsed_seconds','make_exit_code','route_drc_errors','stage_seconds')},
 detailed_route=rte,
 finish_metrics={k:rep.get(k) for k in ('finish__design__die__area','finish__design__nets','finish__design__instance__count',
   'finish__power__total','finish__timing__setup__ws','finish__timing__setup__tns','finish__timing__hold__ws','finish__timing__hold__tns',
   'finish__design_powergrid__drop__worst__net:VDD__corner:default','finish__design_powergrid__drop__worst__net:VSS__corner:default')},
 audit=dict(text=audit.strip().splitlines()[-8:],
   antenna_nets=int(re.search(r'PLATFORM_AUDIT_ANTENNA nets=(\d+)',audit).group(1)) if 'PLATFORM_AUDIT_ANTENNA' in audit else None,
   pins_line=[l for l in audit.splitlines() if 'PLATFORM_AUDIT_PINS' in l]),
 fullchip_sta_v3=dict(
   setup_wns_ns=float(setup.group(1)) if setup else None,
   setup_tns_ns=float(setup.group(2)) if setup else None,
   hold_wns_ns=float(hold.group(1)) if hold else None,
   hold_tns_ns=float(hold.group(2)) if hold else None,
   top_parasitics='real OpenRCX 6_final.spef from DRC-0 top route',
   block_parasitics='real routed block 6_final.spef of all four blocks',
   report='gpu/evidence/fullchip-sta-v3/fullchip.rpt',
   log_wsl=str(STA/'sta-real.log')),
 artifacts={},
)
for p in [R/'6_final.v',R/'6_final.spef',R/'6_final.sdc',W/'config.mk',ROOT/'build/student-mini/gpu-top-v3/config.mk',ROOT/'build/student-mini/gpu-top-v3/io.tcl',ROOT/'build/student-mini/gpu-top-v3/macro-placement.tcl',W/'config.mk']:
    if p.exists(): info['artifacts'][str(p)]=sha(p)
# include key scripts/files in repo evidence
fix=EV/'top-route-fixes'
for src,name in [(ROOT/'build/student-mini/gpu-top-v3/macro-placement.tcl','gpu-top-v3-macro-placement.tcl'),
                 (ROOT/'scripts/prepare_student_mini_gpu_top.py','prepare_student_mini_gpu_top.py'),
                 (ROOT/'integration/student-mini/top_pre_grt_full_layers.tcl','top_pre_grt_full_layers.tcl')]:
    if src.exists(): shutil.copyfile(src,fix/name)
(REPO/'gpu/evidence/top-route-v3.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(info,indent=2)[:5000])
