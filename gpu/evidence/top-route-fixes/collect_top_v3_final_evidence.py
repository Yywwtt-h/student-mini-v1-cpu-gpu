import hashlib, json, shutil, re
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
FLOW=Path('/home/ywt/src/orfs-clean-aabf2a/flow')
REPO=Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu')
W=ROOT/'build/student-mini/platform-physical/b03cd8c42ce1259e020d5f5329aab6a4fbb768583f27aa2fd23a230bb1784916'
W0=ROOT/'build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738'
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
# preserve previous pre-antenna copies if final overwrites
for src,name in [(STA/'fullchip.rpt','fullchip.rpt'),(L/'6_report.json','6_report.json'),(L/'5_2_route.json','5_2_route.initial.json'),(W/'audit.log','audit.log'),(W/'audit-pins.log','audit-pins.log'),(W/'completion.json','completion.json')]:
    if src.exists(): shutil.copyfile(src,DST/name)
# copy pre-antenna route json from earlier evidence if available not overwritten? keep 5_2_route.json old as well
oldj=DST/'5_2_route.json'
if oldj.exists() and not (DST/'5_2_route.pre-antenna.json').exists():
    shutil.copyfile(oldj,DST/'5_2_route.pre-antenna.json')
# parse
comp=json.loads((W/'completion.json').read_text())
rep=json.loads((L/'6_report.json').read_text())
rte=json.loads((L/'5_2_route.json').read_text())
audit=(W/'audit.log').read_text(errors='replace')
sta=(STA/'sta-real.log').read_text(errors='replace')
setup=re.search(r'STUDENT_MINI_FULLCHIP_SETUP\s+worst slack max (\S+)\s+tns max (\S+)',sta)
hold=re.search(r'STUDENT_MINI_FULLCHIP_HOLD\s+worst slack min (\S+)\s+tns min (\S+)',sta)
# antenna rounds summary from logs
rounds=[]
for i in range(1,8):
    d=ROOT/f'build/student-mini/top-v3-ant{i}'
    f=d/('antenna1.log' if i==1 else 'antenna.log.full')
    if not f.exists(): continue
    t=f.read_text(errors='replace')
    before=re.search(r'STUDENT_MINI_ANTENNA_BEFORE (\d+)',t)
    after=re.search(r'STUDENT_MINI_ANTENNA_AFTER (\d+)',t)
    ins=re.findall(r'Inserted (\d+) diodes',t)
    spl=re.search(r'STUDENT_MINI_ANTENNA_SPLIT pins=(\d+) buffers=(\d+)',t)
    mode=re.search(r'STUDENT_MINI_ANTENNA_MODE (\S+)',t)
    rounds.append(dict(round=i, mode=(mode.group(1) if mode else ('split' if spl else 'default')),
      before=int(before.group(1)) if before else None,
      after=int(after.group(1)) if after else None,
      diodes_inserted=sum(map(int,ins)) if ins else 0,
      split=({'pins':int(spl.group(1)),'buffers':int(spl.group(2))} if spl else None)))
info=dict(
 schema_version=1,
 final_work=str(W), initial_work=str(W0), variant=V,
 result_directory=str(R), metrics_directory=str(L), reports_directory=str(P),
 top_layout=dict(die_um=10000.0, margin_um=151.64, channel_um=843.88,
   block_origins={'LL':[151.64,151.64],'LR':[5421.64,151.64],'UL':[151.64,5421.64],'UR':[5421.64,5421.64]},
   shifts_um={'low':136.0,'high':870.4,'met5_pdn_pitch_um':27.2}),
 completion={k:comp.get(k) for k in ('status','reason','elapsed_seconds','make_exit_code','route_drc_errors','route_metrics','macro_audit','stage_seconds')},
 initial_route={k:rte.get(k) for k in ('detailedroute__route__drc_errors','detailedroute__route__wirelength','detailedroute__route__vias','detailedroute__antenna__violating__nets','detailedroute__antenna__violating__pins')},
 antenna_repair_rounds=rounds,
 final_audit=dict(text=audit.strip().splitlines()[-8:],
   antenna_nets=int(re.search(r'PLATFORM_AUDIT_ANTENNA nets=(\d+)',audit).group(1)) if 'PLATFORM_AUDIT_ANTENNA' in audit else None,
   pins=[l for l in (W/'audit-pins.log').read_text(errors='replace').splitlines() if 'PLATFORM_AUDIT_PINS' in l]),
 finish_metrics={k:rep.get(k) for k in ('finish__design__die__area','finish__design__nets','finish__design__instance__count',
   'finish__design__instance__count__class:antenna_cell','finish__power__total',
   'finish__timing__setup__ws','finish__timing__setup__tns','finish__timing__hold__ws','finish__timing__hold__tns',
   'finish__design_powergrid__drop__worst__net:VDD__corner:default','finish__design_powergrid__drop__worst__net:VSS__corner:default')},
 fullchip_sta_v3=dict(
   setup_wns_ns=float(setup.group(1)) if setup else None,
   setup_tns_ns=float(setup.group(2)) if setup else None,
   hold_wns_ns=float(hold.group(1)) if hold else None,
   hold_tns_ns=float(hold.group(2)) if hold else None,
   top_parasitics='real OpenRCX 6_final.spef from final DRC-0/antenna-0 top route',
   block_parasitics='real routed block 6_final.spef of all four blocks',
   report='gpu/evidence/fullchip-sta-v3/fullchip.rpt', log_wsl=str(STA/'sta-real.log')),
 artifacts={},
)
for p in [R/'6_final.v',R/'6_final.spef',R/'6_final.sdc',ROOT/'build/student-mini/gpu-top-v3/config.mk',ROOT/'build/student-mini/gpu-top-v3/io.tcl',ROOT/'build/student-mini/gpu-top-v3/macro-placement.tcl']:
    if p.exists(): info['artifacts'][str(p)]=sha(p)
(REPO/'gpu/evidence/top-route-v3.json').write_text(json.dumps(info,indent=2)+'\n')
# antenna rounds summary in fixes
(EV/'top-route-fixes'/'antenna_repair_rounds.json').write_text(json.dumps(rounds,indent=2)+'\n')
print(json.dumps(info,indent=2)[:6000])
