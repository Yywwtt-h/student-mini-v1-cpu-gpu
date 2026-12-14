#!/bin/bash
set -e
ROOT=/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked
TOOL=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/fragment_macro_obs.py
NAMES="vortex_dp_80x64_w4 vortex_sp_32x256_w1 vortex_sp_32x512_w4 vortex_sp_32x1024_w4 vortex_sp_64x128_w8 vortex_sp_128x128_w16"
for n in $NAMES; do
  f=$ROOT/$n/$n.lef
  [ -f "$f.pre-frag" ] || cp -f "$f" "$f.pre-frag"
done
python3 "$TOOL" $(for n in $NAMES; do echo $ROOT/$n/$n.lef; done)
echo "== 64x128 OBS rect counts per layer"
F=$ROOT/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef
python3 - "$F" <<'PY'
import re,sys
lines=open(sys.argv[1]).read().splitlines()
i=next(k for k,l in enumerate(lines) if l.strip()=='OBS')
j=next(k for k in range(i+1,len(lines)) if lines[k].strip()=='END')
cur=None; cnt={}
for l in lines[i+1:j]:
    m=re.match(r'\s*LAYER\s+(\S+)\s*;',l)
    if m: cur=m.group(1); cnt.setdefault(cur,0)
    if re.match(r'\s*RECT',l) and cur: cnt[cur]+=1
print(cnt)
PY
echo "== total lines"
wc -l "$F"
