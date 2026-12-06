import os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from wavinfo import info
root = sys.argv[1]
agg = collections.defaultdict(lambda: collections.Counter())
for d, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.lower().endswith(".wav"): continue
        p = os.path.join(d, f)
        i = info(p)
        k = os.path.relpath(d, root)
        a = agg[k]
        a["n"] += 1
        a[f"{i['rate']}/{i['bits']}b/{i['channels']}ch"] += 1
        a["secs"] += i["frames"] / i["rate"]
        a["samples"] += i["frames"] * i["channels"]
        if i["loops"]: a["looped"] += 1
        if i["root"] is not None: a["smpl"] += 1
for k in sorted(agg):
    a = agg[k]
    print(f"{k:45s} n={a['n']:3d} secs={a['secs']:7.1f} MBf32={a['samples']*4/1e6:7.1f} smpl={a['smpl']} looped={a['looped']} " + " ".join(f"{x}:{v}" for x, v in a.items() if "/" in x))
