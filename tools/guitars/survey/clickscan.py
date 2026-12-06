"""Clicks inside each staged recording (LPC misses away from its first 60 ms), with the level there."""
import sys, os, json, math, glob
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc
from analyse2 import clicks

def one(p):
    x, sr = proc.read(p)
    cl = [c for c in clicks(x, sr, [0.0, 0.02, 0.04]) if c > 0.06]
    out = []
    for c in cl:
        a = int(c * sr)
        lv = 20 * math.log10(np.abs(x[max(0, a - 480): a + 480]).max() + 1e-12)
        out.append((round(c, 3), round(lv, 1)))
    return os.path.basename(p), out

if __name__ == '__main__':
    files = []
    for iid in sys.argv[1:]:
        files += sorted(glob.glob(f'/home/jerry/m2-runs/instruments/inst2/guitars/stage/{iid}/samples/{iid}/*.wav'))
    with Pool(8) as p:
        res = p.map(one, files)
    hits = [(f, c) for f, c in res if c]
    print(f"{len(files)} recordings, {len(hits)} with clicks")
    for f, c in hits:
        print('  ', f, c)
