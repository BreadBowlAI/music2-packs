"""Where the key check's clicks are: which note, how far from its start and its end, and the signal there."""
import sys, os, json, re, math
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rec import load, PACKS, WORK, nname
mod = load(sys.argv[1]); iid = sys.argv[2]; times = [float(t) for t in sys.argv[3:]]
song = os.path.join(WORK, 'songs', f'{mod.PACK}-keys')
clip = json.load(open(os.path.join(song, 'data', iid, 'notes.json')))['clips'][0]
x, sr = sf.read(os.path.join(WORK, 'stage', f'{mod.PACK}-keys.wav'), always_2d=True)
spb = 0.5
for t in times:
    best = None
    for n in clip['notes']:
        s = n['start'] * spb; e = (n['start'] + n['length']) * spb
        if s - 0.1 <= t:
            best = n
    s = best['start'] * spb; e = (best['start'] + best['length']) * spb
    a = int((clip['start'] * spb + t) * sr)
    seg = x[a - int(0.003 * sr): a + int(0.003 * sr)].mean(axis=1)
    d = np.abs(np.diff(seg))
    print(f"{t:8.2f} s: note {best['pitch']} v{best['velocity']} started {t - s:+.3f} s ago, ends {t - e:+.3f} s from its end; "
          f"level there {20 * math.log10(np.abs(seg).max() + 1e-12):.1f} dBFS, biggest step {20 * math.log10(d.max() + 1e-12):.1f} dB, typical {20 * math.log10(np.median(d) + 1e-12):.1f}")
