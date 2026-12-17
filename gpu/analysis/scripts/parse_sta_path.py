#!/usr/bin/env python3
"""Parse the worst setup path out of the v3 full-chip OpenSTA report.

This is a small, dependency-free helper used by the GPU hand-calculation
evidence scripts.  It only parses text that is already checked into the
repository (or passed explicitly); it does not run STA.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# Example path line:
#    0.197   17.290 v vortex_physical_top_q2_inst/wire58992/X (sky130_fd_sc_hd__clkbuf_2)
PATH_LINE = re.compile(
    r"^\s*([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([v^])\s+(\S+)\s+\(([^)]+)\)\s*$"
)
STARTPOINT = re.compile(r"^Startpoint:\s*(\S+)")
ENDPOINT = re.compile(r"^Endpoint:\s*(\S+)")
PATH_GROUP = re.compile(r"^Path Group:\s*(\S+)")
PATH_TYPE = re.compile(r"^Path Type:\s*(\S+)")
SLACK = re.compile(r"^\s*([-+]?\d+\.\d+)\s+slack\s+\((VIOLATED|MET)\)")


def parse_first_path(text: str) -> dict:
    blocks = re.split(r"(?m)^Startpoint:\s*", text)
    if len(blocks) < 2:
        raise ValueError("no Startpoint block found")
    block = "Startpoint: " + blocks[1]
    lines = block.splitlines()
    start = endpoint = group = path_type = None
    stages = []
    data_arrival = required = slack = None
    for line in lines:
        if start is None:
            m = STARTPOINT.match(line)
            if m:
                start = m.group(1)
        if endpoint is None:
            m = ENDPOINT.match(line)
            if m:
                endpoint = m.group(1)
        if group is None:
            m = PATH_GROUP.match(line)
            if m:
                group = m.group(1)
        if path_type is None:
            m = PATH_TYPE.match(line)
            if m:
                path_type = m.group(1)
        m = PATH_LINE.match(line)
        if m:
            delay, time, edge, pin, cell = m.groups()
            stages.append(
                dict(
                    delay_ns=float(delay),
                    arrival_ns=float(time),
                    edge=edge,
                    pin=pin,
                    cell=cell,
                )
            )
        if "data arrival time" in line and path_type == "max":
            m2 = re.match(r"^\s*([-+]?\d+\.\d+)\s+data arrival time", line)
            if m2 and data_arrival is None:
                data_arrival = float(m2.group(1))
        if "data required time" in line:
            m2 = re.match(r"^\s*([-+]?\d+\.\d+)\s+data required time", line)
            if m2 and required is None:
                required = float(m2.group(1))
        m = SLACK.match(line)
        if m and slack is None:
            slack = float(m.group(1))
    return dict(
        startpoint=start,
        endpoint=endpoint,
        path_group=group,
        path_type=path_type,
        data_arrival_ns=data_arrival,
        data_required_ns=required,
        slack_ns=slack,
        stages=stages,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    parsed = parse_first_path(args.report.read_text(encoding="utf-8", errors="replace"))
    if args.json:
        print(json.dumps(parsed, indent=2))
    else:
        print(f"startpoint: {parsed['startpoint']}")
        print(f"endpoint:   {parsed['endpoint']}")
        print(f"group:      {parsed['path_group']}")
        print(f"arrival:    {parsed['data_arrival_ns']} ns")
        print(f"required:   {parsed['data_required_ns']} ns")
        print(f"slack:      {parsed['slack_ns']} ns")
        print(f"stages:     {len(parsed['stages'])}")
        cells = {}
        for s in parsed["stages"]:
            cells[s["cell"]] = cells.get(s["cell"], 0) + 1
        for cell, n in sorted(cells.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  {n:3d}  {cell}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
