#!/bin/bash
G=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu
echo "=== py_compile gpu/tools"
cd "$G/tools" || exit 1
bad=0; n=0
for f in *.py; do
  n=$((n+1))
  if ! python3 -m py_compile "$f" 2>/tmp/pyc.err; then
    bad=$((bad+1)); echo "FAIL $f: $(tail -1 /tmp/pyc.err)";
  fi
done
echo "compiled $n files, failures $bad"
echo "=== bash -n key scripts"
for f in gpu_flat_gp.sh gpu_flat_place.sh gpu_partition.sh gpu_partition3.sh gpu_prepare_blocks.sh gpu_blocks_all.sh stop_all.sh; do
  bash -n "$G/tools/$f" 2>/tmp/sh.err && echo "OK   $f" || echo "FAIL $f: $(tail -1 /tmp/sh.err)"
done
for f in "$G"/scripts/*.sh; do bash -n "$f" 2>/tmp/sh.err && echo "OK   scripts/$(basename "$f")" || echo "FAIL scripts/$(basename "$f")"; done
echo "=== gpu_evidence assumptions"
grep -nE 'gpu-resignoff|gpu-blocks|gpu-block-physical|platform-physical|gpu-fullchip-sta' "$G/tools/gpu_evidence.py" | head
echo "=== gpu_top/gpu_sta assumptions"
grep -nE 'gpu-block-physical|gpu-top|platform-physical|q[0-3]_' "$G/tools/gpu_top.py" "$G/tools/gpu_sta.py" | head
echo "=== chip-guard"
sed -n '1,40p' /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/chip-guard.sh
echo "=== release MANIFEST gpu physical sample"
M=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/release/MANIFEST.sha256
grep -c 'physical/gpu/' "$M" 2>/dev/null
grep 'physical/gpu/' "$M" 2>/dev/null | head -3
