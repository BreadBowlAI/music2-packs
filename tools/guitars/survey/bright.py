"""Per source and layer: median brightness (spectral centroid of the first 300 ms after the onset), loudness
(first 400 ms, K-weighted) and peak, over a few common notes. python -I bright.py <survey name> [notes...]"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc
name = sys.argv[1]
notes = set(int(n) for n in sys.argv[2:])
rows = json.load(open(f'/home/jerry/m2-runs/instruments/inst2/guitars/stage/survey/{name}.json'))
by = collections.defaultdict(list)
for r in rows:
    if r['trigger'] != 'attack' or (notes and r['note'] not in notes) or r['rr'] > 2:
        continue
    x, sr = proc.read(r['src'])
    m = x.mean(axis=1)
    o = proc.onset(x, sr)
    seg = m[o: o + int(0.3 * sr)]
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    by[r['layer']].append((float((X * f).sum() / X.sum()), r['loud'], r['peak_db'], r['note']))
for k in sorted(by):
    v = np.array([q[:3] for q in by[k]])
    print(f"{name} layer {k}: n {len(v)} brightness {np.median(v[:, 0]):6.0f} Hz  loudness {np.median(v[:, 1]):6.1f}  peak {np.median(v[:, 2]):6.1f}")
