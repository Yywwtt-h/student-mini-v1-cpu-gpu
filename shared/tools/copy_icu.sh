#!/bin/bash
podman rm -f libcopy 2>/dev/null || true
podman create --name libcopy docker.io/openroad/flow-ubuntu22.04-builder:latest true
D=/home/ywt/tools/vortex-tools/llvm-vortex/lib
for f in libicuuc.so.70.1 libicudata.so.70.1 libicui18n.so.70.1; do
  podman cp "libcopy:/usr/lib/x86_64-linux-gnu/$f" "$D/$f"
done
cd "$D"
ln -sfn libicuuc.so.70.1 libicuuc.so.70
ln -sfn libicudata.so.70.1 libicudata.so.70
ln -sfn libicui18n.so.70.1 libicui18n.so.70
ls -l libicu*
podman rm -f libcopy
