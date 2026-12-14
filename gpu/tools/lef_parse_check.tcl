read_lef /home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lef/sky130_fd_sc_hd.tlef
read_lef /home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef
foreach f [glob /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/*/*.lef] { read_lef $f }
set db [ord::get_db]
foreach name {vortex_sp_64x128_w8 vortex_sp_128x128_w16} {
  set m [$db findMaster $name]
  puts "MASTER $name obs=[llength [$m getObstructions]]"
}
puts "LEF_PARSE_OK"
