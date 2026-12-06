import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from analyze import *
NOTES = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def nm(s):
    m = re.search(r"(?:^|[_\-])([A-G])(#|b)?(-?\d)(?=[_\-.])", s)
    n = NOTES[m.group(1)] + (1 if m.group(2)=="#" else -1 if m.group(2)=="b" else 0)
    return 12*(int(m.group(3))+1)+n
mode = sys.argv[1]
for p in sys.argv[2:]:
    x, sr = load(p)
    s0 = onset(x, sr)
    if mode == "sus": a, b = s0 + int(0.4*sr), min(len(x), s0 + int(2.5*sr))
    else: a, b = s0 + int(0.03*sr), min(len(x), s0 + int(0.5*sr))
    m, d = measure_pitch(x, sr, a, b, nm(os.path.basename(p)), octaves=(-1,0,1,2), mode="peak" if mode=="peak" else "harmonic")
    print(f"{os.path.basename(p):45s} name={midi_name(nm(os.path.basename(p))):4s} meas={m:7.2f} ({midi_name(round(m))} {100*(m-round(m)):+.0f}c) on={s0/sr:.3f}s {d['scores']}")
