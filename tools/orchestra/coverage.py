"""Which velocity layers (and takes) each demo note reaches, from the SFZ each instrument was made from: proof that
the demo plays every layer.   coverage.py <stage> <pack> <plan.json>"""
import json, os, sys
stage, pack, plan = sys.argv[1:4]
for p in json.load(open(plan)):
    regs = []
    for reg in open(os.path.join(stage, pack, p["id"], p["id"] + ".sfz")).read().split("<region>")[1:]:
        d = dict(kv.split("=", 1) for kv in reg.split() if "=" in kv)
        regs.append(d)
    bands = {(d["lovel"], d["hivel"], d["lokey"]) for d in regs}
    layers_all = {(d["lovel"], d["hivel"]) for d in regs}
    hit = set()
    for n in p["notes"]:
        v = max(1, min(127, round(n["velocity"] * 127)))
        for d in regs:
            if int(d["lokey"]) <= n["pitch"] <= int(d["hikey"]) and int(d["lovel"]) <= v <= int(d["hivel"]):
                hit.add((d["lovel"], d["hivel"]))
    miss = sorted(layers_all - hit, key=lambda b: int(b[0]))
    print(f"{p['id']:24s} layers {len(layers_all)}, played {len(hit)}" + (f"  MISSING {miss}" if miss else ""))
