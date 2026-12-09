#!/bin/bash
ldconfig -p | grep -i icu
echo ===
find / -name 'libicuuc.so*' 2>/dev/null | head
echo ===
cat /etc/os-release | head -2
