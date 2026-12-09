#!/bin/bash
for c in gcc g++ cmake make ninja bison flex swig tclsh git python3 pip3; do
  printf "%-8s " "$c"
  command -v "$c" || echo MISSING
done
echo ---
for p in libtcl8.6 tcl-dev libboost-all-dev libeigen3-dev libspdlog-dev libfmt-dev libreadline-dev; do
  if dpkg -s "$p" >/dev/null 2>&1; then echo "$p OK"; else echo "$p MISSING"; fi
done
echo ---
gcc --version | head -1
cmake --version | head -1
echo 'puts [info patchlevel]' | tclsh
echo ---
ls /usr/lib/x86_64-linux-gnu/libtcl* 2>/dev/null | head
ls /usr/include/boost/version.hpp 2>/dev/null
ls /usr/include/eigen3 2>/dev/null | head -3
