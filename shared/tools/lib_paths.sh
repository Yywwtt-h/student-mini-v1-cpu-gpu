#!/bin/bash
ldd /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad | grep -E 'tclreadline|ortools|absl|yaml-cpp|python3.10'
