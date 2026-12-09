#!/bin/bash
set -x
podman rm -f orcopy 2>/dev/null || true
podman create --name orcopy docker.io/openroad/flow-ubuntu22.04-builder:latest true
mkdir -p /home/ywt/tools
podman cp orcopy:/opt/or-tools /home/ywt/tools/or-tools
podman cp orcopy:/usr/local /home/ywt/tools/usrlocal
podman rm -f orcopy
chown -R ywt:ywt /home/ywt/tools/or-tools /home/ywt/tools/usrlocal
du -sh /home/ywt/tools/or-tools /home/ywt/tools/usrlocal
ls /home/ywt/tools/usrlocal/lib | grep -E 'spdlog|fmt' | head
