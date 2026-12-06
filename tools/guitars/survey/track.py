"""Pitch over time of one recording: harmonic-peaks estimate and YIN in successive windows."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc, wavlib
p, note = sys.argv[1], int(sys.argv[2])
x, sr = proc.read(p)
m = x.mean(axis=1)
o = proc.onset(x, sr, -45)
f0 = wavlib.hz(note)
win = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
out = []
for t in np.arange(0.05, min(4.0, len(m) / sr - win - o / sr), win / 2):
    a = o + int(t * sr)
    seg = m[a: a + int(win * sr)]
    f = wavlib.measure_pitch(seg[:, None], sr, f0, start_s=0, seg_s=win, tol=60)
    y = wavlib.yin(seg, sr, fmin=max(25, f0 / 2.5), fmax=min(4200, f0 * 2.5))
    lv = proc.db(np.sqrt((seg ** 2).mean()))
    out.append('%.2fs %s %s %.0fdB' % (t, '%+6.1f' % wavlib.cents(f, f0) if f else '   -  ', '%+6.1f' % wavlib.cents(y, f0) if y else '   -  ', lv))
print(os.path.basename(p), 'note', note)
print('\n'.join(out))
