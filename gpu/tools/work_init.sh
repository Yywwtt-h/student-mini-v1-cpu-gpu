#!/bin/bash
set -e
W=/home/ywt/gpu-resignoff
mkdir -p "$W"/{build,results,logs,evidence,physical,power,report}
cat > "$W/inputs.lock" <<'EOF'
# GPU re-signoff input lock (no optimization)
platform = sky130hd tt 25C 1.8V
clock = 100 MHz (10 ns)
acceptance = block setup/hold WNS >= 0, top setup/hold WNS >= 0, DRC 0, antenna 0
orfs = aabf2a397059704f68ddafe7e2c8bd1a0e7c65f5
openroad = 26Q3-2130-g90e29809c3 (with third_party/patches/openroad-drt-batch-size.patch)
opensta = 3.1.0
yosys = 0.69 (or ORFS pin, recorded)
verilator = 5.040 (51cdf52d0f3a3e59b51fd87762646a851e9f4aff)
openram = b2b069ce119d1488cbe6883b2240bceb5c7ce29a
vortex = b8c5a24336026d9d029a67197160eee6b017f262
vortex_toolchain = d0e3fed1dbc4bbc882ea7d453d339b8dde874c13 (v3.0.1)
llvm_vortex = 4c836512a60c0b965bb298104e084cd0f07ca962
gpu = Vortex 1c2w4t, L2 0 KiB
EOF
echo "WORK_INIT_DONE $(date -Is)"
ls -la "$W"
