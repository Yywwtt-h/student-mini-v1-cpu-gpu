read_db /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/1_synth.odb
set block [ord::get_db_block]
set masters {vortex_dp_80x64_w4 vortex_sp_32x256_w1 vortex_sp_32x512_w4 vortex_sp_32x1024_w4 vortex_sp_64x128_w8 vortex_sp_128x128_w16}
foreach inst [$block getInsts] {
  set m [[$inst getMaster] getName]
  if {[lsearch -exact $masters $m] >= 0} {
    puts "MACRO_INST [$inst getName] $m"
  }
}
puts "MACRO_INST_DONE"
