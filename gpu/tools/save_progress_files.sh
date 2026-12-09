#!/bin/bash
set -x
OUT=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/evidence/backup-progress
mkdir -p "$OUT/partition-mincut" "$OUT/partition-timing" "$OUT/blocks-7400" "$OUT/rtl"
cp /home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json "$OUT/rtl/" 2>/dev/null
cp /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary/completion.json "$OUT/" 2>/dev/null
P=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition
cp "$P"/d0e2b28ba3187f103ef556db7ca5559dffe6efd6871daa15558d6f8927ccc9d3/completion.json "$OUT/partition-mincut/" 2>/dev/null
cp "$P"/d0e2b28ba3187f103ef556db7ca5559dffe6efd6871daa15558d6f8927ccc9d3/{nets.tsv,ports.tsv,macros.tsv,partition.log} "$OUT/partition-mincut/" 2>/dev/null
cp "$P"/5a5003c032039c50eda980162ab2c2cc0dfe58ce95b75afae95ffad71dec5f1f/completion.json "$OUT/partition-timing/" 2>/dev/null
cp "$P"/5a5003c032039c50eda980162ab2c2cc0dfe58ce95b75afae95ffad71dec5f1f/{nets.tsv,ports.tsv,macros.tsv,partition.log} "$OUT/partition-timing/" 2>/dev/null
B=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1
cp "$B"/summary.json "$B"/common.mk "$B"/top.v "$OUT/blocks-7400/" 2>/dev/null
for q in q0_LL q1_LR q2_UL q3_UR; do
  mkdir -p "$OUT/blocks-7400/$q"
  cp "$B/$q"/{config.mk,constraint.sdc,io.tcl,macro-placement.tcl,budgets.json,chip_pins.json} "$OUT/blocks-7400/$q/" 2>/dev/null
done
cp /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-ring-7400.tcl "$OUT/" 2>/dev/null
cp /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-ring-9000.tcl "$OUT/" 2>/dev/null
cp /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-insts.txt "$OUT/" 2>/dev/null
cp /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk "$OUT/flat-config.mk" 2>/dev/null
du -sh "$OUT"
find "$OUT" -type f | wc -l
