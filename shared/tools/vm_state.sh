#!/bin/bash
uptime
podman ps -a --format '{{.Names}} {{.Status}}' 2>/dev/null | head
date +%H:%M:%S
