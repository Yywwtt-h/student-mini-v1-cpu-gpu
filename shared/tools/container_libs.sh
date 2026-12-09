#!/bin/bash
ls -d /opt/or-tools 2>/dev/null && du -sh /opt/or-tools
ls /opt/or-tools/lib | head
echo ===spdlog
find / -name 'spdlogConfig.cmake' -o -name 'libspdlog.so*' 2>/dev/null | head
echo ===fmt
find / -name 'fmtConfig.cmake' -o -name 'libfmt.so*' 2>/dev/null | head
