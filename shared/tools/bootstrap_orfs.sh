#!/bin/bash
exec > /home/ywt/src/bootstrap_orfs.log 2>&1
set -x
for i in $(seq 1 720); do
  grep -q FETCH_ALL_DONE /home/ywt/src/fetch_all.log 2>/dev/null && break
  sleep 5
done
cd /home/ywt/src/orfs-clean-aabf2a
git submodule update --init --recursive --depth 1 || true
export SUDO_USER=ywt
./setup.sh
chown -R ywt:ywt /home/ywt/src/orfs-clean-aabf2a
sudo -u ywt bash /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/shared/tools/build_orfs.sh
echo "BOOTSTRAP_ORFS_DONE $(date -Is)"
