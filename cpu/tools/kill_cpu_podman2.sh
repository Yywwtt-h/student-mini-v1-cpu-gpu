#!/bin/bash
podman ps --format '{{.ID}} {{.Names}} {{.Status}}' 2>/dev/null
for id in $(podman ps --format '{{.ID}} {{.Names}}' 2>/dev/null | awk 'tolower($0) ~ /(^| )(a2|cpu|orfs)/ {print $1}'); do
  podman kill "$id" 2>&1 | tail -1
done
sleep 2
echo === after
podman ps --format '{{.Names}}' 2>/dev/null
ps -ef | grep -c '[g]lobal_route.tcl'
free -g | head -2
