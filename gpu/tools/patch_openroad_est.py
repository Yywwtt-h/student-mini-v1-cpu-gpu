#!/usr/bin/env python3
"""Guard null routing layers in MakeWireParasitics (estimate_parasitics -global_routing crashes on a
FastRoute segment whose 0-based layer index maps to no tech layer)."""
import pathlib

p = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/src/est/src/MakeWireParasitics.cpp')
s = p.read_text()
if 'student_mini_est_null_guard' in s:
    print('already patched')
    raise SystemExit(0)

# guard both layerRC overloads
old = "  odb::dbTechLayer* layer = tech_->findRoutingLayer(layer_id);\n"
new = ("  odb::dbTechLayer* layer = tech_->findRoutingLayer(layer_id);\n"
       "  if (layer == nullptr) { res = 0.0; cap = 0.0; return; } // student_mini_est_null_guard\n")
n = s.count(old)
if n < 2:
    raise SystemExit(f'expected 2 layerRC sites, found {n}')
s = s.replace(old, new)

# guard the via cut-layer lookup
old2 = ("      odb::dbTechLayer* cut_layer\n"
        "          = tech_->findRoutingLayer(lower_layer)->getUpperLayer();\n")
new2 = ("      odb::dbTechLayer* lower_tech = tech_->findRoutingLayer(lower_layer);\n"
        "      if (lower_tech == nullptr) { continue; } // student_mini_est_null_guard\n"
        "      odb::dbTechLayer* cut_layer = lower_tech->getUpperLayer();\n")
if old2 not in s:
    raise SystemExit('via cut-layer pattern not found')
s = s.replace(old2, new2, 1)
p.write_text(s)
print('patched MakeWireParasitics null-layer guards')
