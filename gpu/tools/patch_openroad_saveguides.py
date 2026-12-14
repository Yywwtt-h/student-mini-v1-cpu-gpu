#!/usr/bin/env python3
"""Guard null routing layers in GlobalRouter::saveGuides so a guide segment whose layer is not
registered is skipped instead of crashing in odb::dbGuide::create (top-level GRT segfault)."""
import pathlib

p = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/src/grt/src/GlobalRouter.cpp')
s = p.read_text()
if 'student_mini_null_layer_guard' in s:
    print('already patched')
    raise SystemExit(0)

pairs = [
    ("            odb::dbTechLayer* layer2 = routing_layers_[layer_idx2];\n"
     "            auto guide1 = odb::dbGuide::create(",
     "            odb::dbTechLayer* layer2 = routing_layers_[layer_idx2];\n"
     "            if (layer1 == nullptr || layer2 == nullptr) { continue; } // student_mini_null_layer_guard\n"
     "            auto guide1 = odb::dbGuide::create("),
    ("            odb::dbTechLayer* via_layer = routing_layers_[via_layer_idx];\n"
     "            auto guide = odb::dbGuide::create(",
     "            odb::dbTechLayer* via_layer = routing_layers_[via_layer_idx];\n"
     "            if (layer == nullptr || via_layer == nullptr) { continue; } // student_mini_null_layer_guard\n"
     "            auto guide = odb::dbGuide::create("),
    ("          odb::dbTechLayer* layer = routing_layers_[segment.init_layer];\n"
     "          // Set guide flag when it is jumper",
     "          odb::dbTechLayer* layer = routing_layers_[segment.init_layer];\n"
     "          if (layer == nullptr) { continue; } // student_mini_null_layer_guard\n"
     "          // Set guide flag when it is jumper"),
]
for old, new in pairs:
    if old not in s:
        raise SystemExit('pattern not found:\n' + old)
    s = s.replace(old, new, 1)
p.write_text(s)
print('patched saveGuides with null-layer guards')
