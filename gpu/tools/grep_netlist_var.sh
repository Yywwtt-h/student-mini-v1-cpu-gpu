#!/bin/bash
grep -n 'SYNTH_NETLIST_FILES' /home/ywt/src/orfs-clean-aabf2a/flow/Makefile | head
echo ===
grep -n 'SYNTH_NETLIST_FILES' /home/ywt/src/orfs-clean-aabf2a/flow/scripts/*.tcl /home/ywt/src/orfs-clean-aabf2a/flow/Makefile
