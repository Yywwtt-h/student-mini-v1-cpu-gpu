#!/bin/bash
# detach a script from the calling WSL session
script="$1"
setsid bash "$script" </dev/null >/dev/null 2>&1 &
disown || true
echo "launched $script pid $!"
