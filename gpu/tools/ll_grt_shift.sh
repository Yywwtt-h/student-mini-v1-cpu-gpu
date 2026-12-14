#!/bin/bash
set -x
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
L=$FLOW/logs/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/q0_LL
rm -f "$R"/2_*.odb "$R"/3_*.odb "$R"/4_*.odb "$R"/5_*.odb "$R"/6_*.odb "$R"/route.guide "$R"/*.lef "$R"/*_typ.lib
rm -f "$L"/2_* "$L"/3_* "$L"/4_* "$L"/5_* "$L"/6_*
make -C "$FLOW" DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT=student-mini-gpu-block-q0_LL NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= 5_1_grt
echo "GRT_EXIT=$?"
python3 - "$R/route.guide" <<'PY'
import re,sys
guide=sys.argv[1]
# new slice5 footprint: x 220000..923790, y 444240..812480
BX=(220000,444240,923790,812480)
def ov(x1,y1,x2,y2): return x1<BX[2] and BX[0]<x2 and y1<BX[3] and BX[1]<y2
cur=None; body=False; n=0
for line in open(guide,errors='replace'):
    s=line.strip()
    if s=='(': body=True; continue
    if s==')': body=False; cur=None; continue
    if not body: cur=s; continue
    m=re.match(r'(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\w+)',s)
    if m and cur and 'g_data_slice\\[0\\]' in cur:
        x1,y1,x2,y2,lay=int(m.group(1)),int(m.group(2)),int(m.group(3)),int(m.group(4)),m.group(5)
        if ov(x1,y1,x2,y2):
            n+=1
            if n<=8: print('THRU',cur[-30:],lay,x1,y1,x2,y2)
print('slice0 guide segments through new slice5 footprint:',n)
PY
