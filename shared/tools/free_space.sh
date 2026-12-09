#!/bin/bash
set -x
du -sh /home/ywt/cpu-resignoff/mini/a2/orfs /home/ywt/cpu-resignoff/mini/a2/open_pdks 2>/dev/null
rm -rf /home/ywt/cpu-resignoff/mini/a2/orfs /home/ywt/cpu-resignoff/mini/a2/open_pdks
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault
rm -f "$FLOW"/1_1_yosys_canonicalize.rtlil "$FLOW"/1_synth.odb "$FLOW"/2_1_floorplan.odb \
      "$FLOW"/2_2_floorplan_macro.odb "$FLOW"/2_3_floorplan_tapcell.odb "$FLOW"/2_4_floorplan_pdn.odb \
      "$FLOW"/2_floorplan.odb "$FLOW"/3_1_place_gp_skip_io.odb "$FLOW"/3_2_place_iop.odb
P=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition
rm -rf "$P"/7bd9d18ce2c5ca3413157ca51ee350e6cb7c5799981d7c03350442ba44698df1 \
       "$P"/78167cfdee4570956c5b95ed1781180999d6827d58b5e4f6a56971832edec780 \
       "$P"/f9e737f1d1514936801054bc520d8fa2cc3aa06a1c512d0b5cd1343b79806db8
df -h / | tail -1
du -sh /home/ywt /home/ywt/gpu-resignoff 2>/dev/null
