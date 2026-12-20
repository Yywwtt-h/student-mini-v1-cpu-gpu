#!/bin/bash
# Copy compact raw GPU logs/summaries into the repository so every report
# claim can be checked without the WSL scratch tree.
set -euo pipefail
REPO=${REPO:-/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu}
RAW=$REPO/gpu/evidence/raw
ROOT=${ROOT:-/home/ywt/gpu-resignoff}
TOP_STA=/home/ywt/gpu-resignoff/sources/build/student-mini/top-real-v3/sta-real.log
TOP_V3=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738
LOGS=/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top/student-mini-gpu-final-794b653968028600

mkdir -p "$RAW/fullchip-sta-v3" "$RAW/top-v3" "$RAW/nano" "$RAW/gate-replay"
gzip -c "$TOP_STA" > "$RAW/fullchip-sta-v3/sta-real.log.gz"
cp "$TOP_V3/completion.json" "$RAW/top-v3/completion.json"
cp "$TOP_V3/audit.log" "$RAW/top-v3/audit.log"
cp "$TOP_V3/audit-pins.log" "$RAW/top-v3/audit-pins.log"
gzip -c "$TOP_V3/antenna7.log" > "$RAW/top-v3/antenna7.log.gz"
gzip -c "$TOP_V3/make-finish.log" > "$RAW/top-v3/make-finish.log.gz"
gzip -c "$LOGS/5_2_route.log" > "$RAW/top-v3/5_2_route.log.gz"
cp "$LOGS/5_2_route.json" "$RAW/top-v3/5_2_route.json"
cp "$LOGS/6_report.json" "$RAW/top-v3/6_report.json"
gzip -c "$LOGS/6_report.log" > "$RAW/top-v3/6_report.log.gz"

BASE=$ROOT/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb/runs
OPT=$ROOT/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9/runs
for tag in 2f4 0a7 823 bc1; do
  gzip -c "$BASE/base-$tag/transcript.log" > "$RAW/nano/base-$tag.transcript.log.gz"
  gzip -c "$OPT/opt-$tag/transcript.log" > "$RAW/nano/opt-$tag.transcript.log.gz"
done
gzip -c "$ROOT/native-trunc-base-rtl/9f4df5a0c67a9f915b4c5fe117da0b63c312b2e9a90a57cd07c689b696028e97/runs/first-base/transcript.log" \
  > "$RAW/nano/first-base.transcript.log.gz"
gzip -c "$ROOT/native-trunc-opt-rtl/72070ea7f14baddec0625f1ea13ace9b5439a10b2f9eb93f68ba3ffcf8453339/runs/first-opt/transcript.log" \
  > "$RAW/nano/first-opt.transcript.log.gz"

if [ -f "$ROOT/gate-replay/replay-p1-0000.log" ]; then
  cp "$ROOT/gate-replay/replay-p1-0000.log" "$RAW/gate-replay/replay-p1-0000.log"
fi
if [ -f "$ROOT/gate-replay/replay-p2-0330.log" ]; then
  cp "$ROOT/gate-replay/replay-p2-0330.log" "$RAW/gate-replay/replay-p2-0330.log"
fi
if [ -f "$ROOT/gate-replay/replay-p2-0330-p2patch.log" ]; then
  cp "$ROOT/gate-replay/replay-p2-0330-p2patch.log" "$RAW/gate-replay/replay-p2-0330-p2patch.log"
fi

# P2 fast-numeric RTL replay raw evidence: representative records/transcripts
# plus a compact index of all 1020 P2 record.json files (340 ordinals x classes 0/4/7).
if [ -f "$ROOT/p2-gpu-work.txt" ]; then
  P2WORK=$(cat "$ROOT/p2-gpu-work.txt")
  mkdir -p "$RAW/p2"
  for rec in 0330-c0 0370-c0 0570-c0 0990-c0; do
    cp "$P2WORK/runs/$rec/record.json" "$RAW/p2/$rec.record.json"
    gzip -c "$P2WORK/runs/$rec/transcript.log" > "$RAW/p2/$rec.transcript.log.gz"
  done
  # Representative final-source P1/P3 transcripts from the same full-1000 work tree.
  for rec in 0000-c0 0660-c0; do
    if [ -f "$P2WORK/runs/$rec/record.json" ]; then
      cp "$P2WORK/runs/$rec/record.json" "$RAW/p2/final-$rec.record.json"
      gzip -c "$P2WORK/runs/$rec/transcript.log" > "$RAW/p2/final-$rec.transcript.log.gz"
    fi
  done
  python3 - "$P2WORK" "$RAW/p2/all-records.jsonl.gz" <<'PY'
import json, gzip, sys
from pathlib import Path
work = Path(sys.argv[1])
out = Path(sys.argv[2])
rows = []
for p in sorted((work / "runs").glob("*-c*/record.json")):
    o = p.parent.name.split("-")[0]
    if 330 <= int(o) <= 659 or 990 <= int(o) <= 999:
        rows.append(json.loads(p.read_text()))
payload = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode("utf-8")
out.write_bytes(gzip.compress(payload, mtime=0))
print("p2 raw records:", len(rows))
PY
fi

# Native Nano all-12 + open-question full RTL transcripts (new lengths + open).
if [ -f "$ROOT/native-full12-work.json" ]; then
  mkdir -p "$RAW/nano/full12"
  python3 - "$ROOT/native-full12-work.json" "$RAW/nano/full12" \
    "$ROOT/sources/build/student-mini/native-image-open/sqrt5" <<'PY'
import gzip, json, shutil, sys
from pathlib import Path
work_map = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
open_dir = Path(sys.argv[3])
seen = set()
for entry in work_map.values():
    work = Path(entry["work"])
    runs = work / "runs"
    if not runs.is_dir():
        continue
    for run in sorted(runs.iterdir()):
        rec = run / "record.json"
        tr = run / "transcript.log"
        if not rec.is_file() or not tr.is_file():
            continue
        label = work.name[:8] + "-" + run.name
        if label in seen:
            continue
        seen.add(label)
        data = tr.read_bytes()
        (out / f"{label}.transcript.log.gz").write_bytes(gzip.compress(data, mtime=0))
for tag, od in [("sqrt5", "open-question"), ("hello_ma", "open-hello_ma"), ("who", "open-who"), ("math34", "open-math34")]:
    open_dir_i = open_dir.parent / tag
    if not open_dir_i.is_dir():
        continue
    for name, suffix in [("manifest.json", ".manifest.json"),
                         ("host-golden.json", ".host-golden.json"),
                         ("student_mini_native_image.h", ".student_mini_native_image.h")]:
        p = open_dir_i / name
        if p.is_file():
            shutil.copyfile(p, out / (od + suffix))
    img = open_dir_i / "image.bin"
    if img.is_file():
        (out / (od + ".image.bin.gz")).write_bytes(gzip.compress(img.read_bytes(), mtime=0))
# Also copy the length-7 open-probe transcript from the old work directory.
old_work = Path("/home/ywt/gpu-resignoff/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb")
for label, work, run in [("786fc3c7", old_work, "base-open-hello_ma"),
                         ("786fc3c7", Path("/home/ywt/gpu-resignoff/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9"), "opt-open-hello_ma")]:
    tr = work / "runs" / run / "transcript.log"
    if tr.is_file():
        (out / f"{label}-{run}.transcript.log.gz").write_bytes(gzip.compress(tr.read_bytes(), mtime=0))
summary = Path(sys.argv[1]).parent / "logs" / "native-full12" / "native-full12-run-summary.json"
if summary.is_file():
    (out / "run-summary.json").write_bytes(summary.read_bytes())
print("nano full12 transcripts:", len(seen))
PY
fi

# Native Nano gate replay macro-collision root-cause evidence (if generated).
if [ -d "$ROOT/gate-replay/macro-order-evidence" ]; then
  mkdir -p "$RAW/nano/gate-opt-daf-macro-order"
  cp -f "$ROOT/gate-replay/macro-order-evidence/"* "$RAW/nano/gate-opt-daf-macro-order/"
  for name in trace-91565 trace-91620; do
    src="$ROOT/gate-replay/matrix-dbg/$name.txt"
    if [ -f "$src" ]; then
      gzip -c "$src" > "$RAW/nano/gate-opt-daf-macro-order/$name.txt.gz"
    fi
  done
fi
if [ -f "$ROOT/gate-replay/nano-opt-daf-trace-eq4/native-gate-replay.json" ]; then
  mkdir -p "$RAW/nano/gate-opt-daf-stale-boundary"
  cp -f "$ROOT/gate-replay/nano-opt-daf-trace-eq4/native-gate-replay.json" "$RAW/nano/gate-opt-daf-stale-boundary/native-gate-replay.json"
fi
if [ -f "$ROOT/final-recon/boundary/completion.json" ]; then
  mkdir -p "$RAW/nano/gate-opt-daf"
  cp -f "$ROOT/final-recon/boundary/completion.json" "$RAW/nano/gate-opt-daf/boundary-completion.json"
fi
if [ -d "$ROOT/gate-replay/port-fix" ]; then
  mkdir -p "$RAW/gate-replay/port-fix"
  cp -f "$ROOT/gate-replay/port-fix/"* "$RAW/gate-replay/port-fix/"
fi
if [ -d "$ROOT/gate-replay/verilator-engine" ]; then
  mkdir -p "$RAW/gate-replay/verilator-engine"
  cp -Rf "$ROOT/gate-replay/verilator-engine/." "$RAW/gate-replay/verilator-engine/"
fi
if [ -d "$ROOT/gate-replay/matrix-opt-final-recon" ] && [ -d "$ROOT/gate-replay/matrix-base-orig-recon" ]; then
  mkdir -p "$RAW/gate-matrix"
  for tag in opt-final-recon base-orig-recon; do
    d="$ROOT/gate-replay/matrix-$tag"
    cp -f "$d/summary.json" "$RAW/gate-matrix/$tag.summary.json"
    if [ -f "$d/qualify.txt" ]; then cp -f "$d/qualify.txt" "$RAW/gate-matrix/$tag.qualify.txt"; fi
    if [ -f "$d/run.log" ]; then cp -f "$d/run.log" "$RAW/gate-matrix/$tag.run.log"; fi
    python3 - "$d/ordinals" "$RAW/gate-matrix/$tag.ordinals.jsonl.gz" <<'PY'
import gzip, json, sys
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = [json.loads(p.read_text()) for p in sorted(src.glob("*.json"))]
payload = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode("utf-8")
out.write_bytes(gzip.compress(payload, mtime=0))
print("gate matrix rows:", len(rows), out.name)
PY
  done
fi

# Hashes make the copied raw logs self-checking.
( cd "$RAW" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum ) > "$RAW/SHA256SUMS"
echo "copied raw evidence: $(wc -l < "$RAW/SHA256SUMS") files"
