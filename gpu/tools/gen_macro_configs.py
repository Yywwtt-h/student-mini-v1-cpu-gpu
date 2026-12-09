#!/usr/bin/env python3
import os

specs = [
    ("vortex_sp_32x256_w1", 32, 256, 32),
    ("vortex_sp_32x512_w4", 32, 512, 8),
    ("vortex_sp_32x1024_w4", 32, 1024, 8),
    ("vortex_sp_64x128_w8", 64, 128, 8),
    ("vortex_sp_128x128_w16", 128, 128, 8),
    ("vortex_dp_80x64_w4", 80, 64, 20),
]
base = "/home/ywt/gpu-resignoff/openram"
os.makedirs(base + "/configs", exist_ok=True)
for name, word, words, wsize in specs:
    os.makedirs(f"{base}/out/{name}", exist_ok=True)
    path = f"{base}/configs/{name}.py"
    with open(path, "w") as f:
        f.write(f'''word_size = {word}
num_words = {words}
write_size = {wsize}
num_banks = 1
num_rw_ports = 0
num_r_ports = 1
num_w_ports = 1
local_array_size = 16
use_nix = False
tech_name = "sky130"
nominal_corner_only = True
route_supplies = False
perimeter_pins = False
check_lvsdrc = False
uniquify = True
output_name = "{name}"
output_path = "{base}/out/{name}/"
''')
    print(path)
