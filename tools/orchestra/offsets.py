import sys, os, re, collections
sys.path.insert(0, os.path.dirname(__file__))
from sfzref import parse
NOTES = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def name_midi(s):
    m = re.search(r"(?:^|[_\-])([A-G])(#|b)?(-?\d)(?=[_\-.])", s)
    if not m: return None
    n = NOTES[m.group(1)] + (1 if m.group(2)=="#" else -1 if m.group(2)=="b" else 0)
    return 12*(int(m.group(3))+1)+n
for p in sorted(sys.argv[1:]):
    rs = parse(p); offs = collections.Counter(); vels = set(); dp = None
    for r in rs:
        dp = r.get("default_path")
        nm = name_midi(os.path.basename(r.get("sample","")))
        if nm is not None and "pitch_keycenter" in r: offs[int(r["pitch_keycenter"])-nm] += 1
        vels.add((r.get("lovel"), r.get("hivel"), r.get("volume"), r.get("tune")))
    rel = [r.get("ampeg_release") for r in rs][:1]
    print(f"{os.path.basename(p):28s} {dp!s:40s} n={len(rs):3d} offs={dict(offs)} rel={rel} vel/vol={sorted(vels, key=str)[:5]}")
