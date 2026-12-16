from pathlib import Path
p=Path('/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/src/grt/src/GlobalRouter.cpp')
s=p.read_text()
old="""  // if layer is max or min, then all obs the nearest layer are added
  if (layer == getMaxRoutingLayer()
      && macro_obs_per_layer.contains(layer - 1)) {
    extended_obs = macro_obs_per_layer.at(layer - 1);
  }
"""
new="""  // if layer is max or min, then all obs the nearest layer are added
  // student_mini_top_met5_guard: do not copy the met4 macro obstruction onto
  // met5 when the top LEF intentionally has no met5 obstruction (hardened
  // quadrant abstracts carry only met5 power grid, so top-level signals may
  // route on met5 over the blocks).
  if (layer == getMaxRoutingLayer()
      && macro_obs_per_layer.contains(layer)) {
    extended_obs = macro_obs_per_layer.at(layer);
  }
"""
if 'student_mini_top_met5_guard' not in s:
    if old not in s:
        raise SystemExit('old text not found')
    s=s.replace(old,new,1)
    p.write_text(s)
print('patched', p)
