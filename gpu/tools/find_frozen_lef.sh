#!/bin/bash
echo === wsl home
find /home/ywt -name 'vortex_sp_*.lef' 2>/dev/null | grep -v '/build/openram/vortex-banked/' | head -20
echo === size search
for f in $(find /home/ywt -name 'vortex_*.lef' 2>/dev/null | head -40); do
  s=$(grep -m1 'SIZE' "$f" 2>/dev/null)
  echo "$f :: $s"
done | grep -E '543.9|700.26|491.18|616.18|394.21' | head
echo === windows
find /mnt/c/Users/19201/Desktop /mnt/c/Users/19201/Downloads -name 'vortex_*.lef' 2>/dev/null | head -10
echo DONE
