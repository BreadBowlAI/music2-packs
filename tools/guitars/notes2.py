"""Each solo note of a demo render: its peak and its loudness (K-weighted, first 400 ms), so levels across the
keyboard and velocity can be read; and the chord's and the strum's peaks.   python -I notes2.py <song> <render.wav>"""
import json, math, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proc
from rec import nname
song, wav = sys.argv[1], sys.argv[2]
x, sr = sf.read(wav, always_2d=True)
for s in json.load(open(os.path.join(song, 'sections.json'))):
    notes = s['notes']
    starts = sorted(set(round(n[1], 6) for n in notes))
    out = []
    groups = {}
    for n in notes:
        groups.setdefault(round(n[1]), []).append(n)
    for b, g in sorted(groups.items()):
        t0 = s['start'] + min(n[1] for n in g) * 0.5
        a = int(t0 * sr)
        nxt = [st for st in starts if st > max(n[1] for n in g) + 0.2]
        end = int((s['start'] + (nxt[0] if nxt else max(n[1] + n[2] for n in g) + 2) * 0.5) * sr)
        seg = x[a:end]
        pk = proc.db(float(np.abs(seg).max()))
        ld = proc.loudness(seg, sr, 0, 0.4)
        label = '+'.join(nname(n[0]) for n in g) if len(g) > 1 else nname(g[0][0])
        out.append(f"{label}@{g[0][3]:.2f}: peak {pk:5.1f} loud {ld:5.1f}")
    print(f"{s['id']}:\n  " + '\n  '.join(out))
