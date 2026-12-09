#!/bin/bash
ps -ef | grep sram_compiler | grep -v grep | head -3
echo === log
tail -4 /home/ywt/gpu-resignoff/logs/openram_supply_probe.log
ls -la /home/ywt/gpu-resignoff/openram/probe_supply/
