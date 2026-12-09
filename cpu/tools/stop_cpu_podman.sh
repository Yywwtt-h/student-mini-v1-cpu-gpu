#!/bin/bash
set -x
podman ps --format '{{.Names}} {{.Status}}' 2>/dev/null
podman stop -t 20 a2banks2 2>&1 | tail -2
sleep 2
podman ps --format '{{.Names}}' 2>/dev/null
free -g | head -2
