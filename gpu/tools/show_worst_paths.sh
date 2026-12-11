#!/bin/bash
L=/home/ywt/gpu-resignoff/logs/q1_sta.log
sed -n '88133,88188p' "$L"
echo "=================== SRAM read path"
sed -n '88389,88482p' "$L"
