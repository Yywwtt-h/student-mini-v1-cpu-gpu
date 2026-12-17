#!/usr/bin/env python3
import re
import sys
from pathlib import Path

LIB = Path("/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
text = LIB.read_text(encoding="utf-8", errors="replace")
for name in sys.argv[1:]:
    m = re.search(r'cell\s*\(\s*"?' + re.escape(name) + r'"?\s*\)\s*\{', text)
    if not m:
        print("NOT FOUND", name)
        continue
    # find balanced body
    i = m.end() - 1
    depth = 0
    j = i
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    body = text[i:j+1]
    print("===", name, "len", len(body))
    # pin caps
    for pm in re.finditer(r'pin\s*\(\s*"?([^\s")]+)"?\s*\)\s*\{', body):
        pin = pm.group(1)
        s = pm.end() - 1
        d = 0
        k = s
        while k < len(body):
            if body[k] == "{":
                d += 1
            elif body[k] == "}":
                d -= 1
                if d == 0:
                    break
            k += 1
        pbody = body[s:k+1]
        cm = re.search(r'(?<![A-Za-z_])capacitance\s*:\s*([-+0-9.eE]+)', pbody)
        print(" pin", pin, "cap", cm.group(1) if cm else None)
    # first timing values snippet
    for tm in list(re.finditer(r'timing\s*\(\s*\)\s*\{', body))[:2]:
        print(body[tm.start():tm.start()+1200])
