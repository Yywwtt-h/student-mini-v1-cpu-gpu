#!/bin/bash
set -x
podman rm -f orcopy 2>/dev/null || true
podman create --name orcopy docker.io/openroad/flow-ubuntu22.04-builder:latest true
podman cp orcopy:/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad /home/ywt/.local/bin/openroad-26q1
podman cp orcopy:/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/sta /home/ywt/.local/bin/sta-26q1
podman cp orcopy:/OpenROAD-flow-scripts/tools/install/yosys/bin/yosys /home/ywt/.local/bin/yosys-063
podman rm -f orcopy
chmod +x /home/ywt/.local/bin/openroad-26q1 /home/ywt/.local/bin/sta-26q1 /home/ywt/.local/bin/yosys-063
chown ywt:ywt /home/ywt/.local/bin/openroad-26q1 /home/ywt/.local/bin/sta-26q1 /home/ywt/.local/bin/yosys-063
/home/ywt/.local/bin/openroad-26q1 -version
/home/ywt/.local/bin/sta-26q1 -version
/home/ywt/.local/bin/yosys-063 -V
ldd /home/ywt/.local/bin/openroad-26q1 | grep 'not found' || true
