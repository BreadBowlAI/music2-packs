"""Read VSCO's own SFZ files (reference only): sample -> opcodes, with group/global inheritance."""
import re, sys
def parse(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    txt = re.sub(r"//[^\n]*", "", txt)
    toks = re.findall(r"<(\w+)>|(\w+)=([^\s<]*(?:\s(?![\w]+=|<)[^\s<]+)*)", txt)
    ctx = {"control": {}, "global": {}, "master": {}, "group": {}}
    cur = None; regions = []
    for hdr, k, v in toks:
        if hdr:
            if hdr == "region":
                cur = {}; regions.append(cur)
            else:
                if hdr == "global": ctx["master"] = {}; ctx["group"] = {}
                if hdr == "master": ctx["group"] = {}
                ctx[hdr] = {}; cur = ctx[hdr]
            continue
        cur[k] = v.strip()
    out = []
    # re-run with inheritance (simple: snapshot at region creation)
    ctx = {"control": {}, "global": {}, "master": {}, "group": {}}; cur = None
    for hdr, k, v in toks:
        if hdr:
            if hdr == "region":
                r = {}; r.update(ctx["control"]); r.update(ctx["global"]); r.update(ctx["master"]); r.update(ctx["group"])
                out.append(r); cur = r
            else:
                if hdr == "global": ctx["master"] = {}; ctx["group"] = {}
                if hdr == "master": ctx["group"] = {}
                ctx[hdr] = {}; cur = ctx[hdr]
            continue
        cur[k] = v.strip()
    return out
if __name__ == "__main__":
    for p in sys.argv[1:]:
        print("==", p)
        for r in parse(p):
            print(" ", r.get("sample"), {k: v for k, v in r.items() if k not in ("sample", "default_path", "group_label")})
