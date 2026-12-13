"""Flatten Naked Drums' ARIA SFZ (#define, #include, <global>/<master>/<group>/<region>) into one JSON list of
regions, each with every opcode it inherits, and the default CC values the <control> headers set.

    python -I sfzflat.py <sfz file> <out.json>

Reads text only; runs nothing from the source.
"""
import json
import os
import re
import sys

DEF = re.compile(r"#define\s+(\$\w+)\s+(\S+)")
INC = re.compile(r'#include\s+"([^"]+)"')
HDR = re.compile(r"<(\w+)>")


def expand(text, defs):
    # Replace each $NAME with the longest defined name that matches there.
    names = sorted(defs, key=len, reverse=True)
    out, i = [], 0
    while i < len(text):
        if text[i] == "$":
            for n in names:
                if text.startswith(n, i):
                    out.append(defs[n])
                    i += len(n)
                    break
            else:
                out.append("$")
                i += 1
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def lines_of(path, defs, base=None):
    base = base or os.path.dirname(path)  # SFZ includes are relative to the top file
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.split("//")[0].rstrip("\n")
        if not line.strip():
            continue
        if "#define" in line:
            for m in DEF.finditer(line):
                defs[m.group(1)] = m.group(2)
            continue
        m = INC.search(line)
        if m:
            yield from lines_of(os.path.normpath(os.path.join(base, m.group(1))), defs, base)
            continue
        yield expand(line, defs)


def opcodes(text):
    # key=value pairs; a value runs to the next " key=" (labels hold spaces).
    out = {}
    parts = re.split(r"\s+(?=\w+=)", text.strip())
    for p in parts:
        if "=" in p:
            k, v = p.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def flatten(path):
    defs = {}
    levels = {"control": {}, "global": {}, "master": {}, "group": {}}
    order = ["control", "global", "master", "group", "region"]
    cur = None
    regions = []
    control = {}
    pending = None

    def close():
        nonlocal pending
        if pending is not None:
            r = {}
            for lv in ["global", "master", "group"]:
                r.update(levels[lv])
            r.update(pending)
            regions.append(r)
            pending = None

    for line in lines_of(path, defs):
        pos = 0
        for m in HDR.finditer(line):
            chunk = line[pos:m.start()]
            if chunk.strip():
                feed(cur, chunk, levels, control, lambda: pending)
                if cur == "region":
                    pending.update(opcodes(chunk))
            close()
            cur = m.group(1)
            if cur == "region":
                pending = {}
            elif cur in levels:
                levels[cur] = {}
                # a new outer header resets the inner ones
                for inner in order[order.index(cur) + 1:]:
                    if inner in levels:
                        levels[inner] = {}
            pos = m.end()
        chunk = line[pos:]
        if chunk.strip():
            if cur == "region":
                pending.update(opcodes(chunk))
            else:
                feed(cur, chunk, levels, control, None)
    close()
    return {"control": control, "regions": regions}


def feed(cur, chunk, levels, control, _):
    if cur == "region":
        return
    ops = opcodes(chunk)
    if cur == "control":
        control.update(ops)
    elif cur in levels:
        levels[cur].update(ops)
    elif cur is None:
        control.update(ops)  # label_cc / set_hdcc lines before any header


if __name__ == "__main__":
    d = flatten(sys.argv[1])
    json.dump(d, open(sys.argv[2], "w"), indent=0)
    print(len(d["regions"]), "regions")
