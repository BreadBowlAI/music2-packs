"""Per file: onset (ms), first sample vs peak, time from onset to fall 30/40/50/60 dB under the peak (50 ms RMS), noise floor."""
import sys, os, math
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc
def db(x): return 20*math.log10(max(x,1e-12))
rows = []
for p in sys.argv[1:]:
    x, sr = sf.read(p, always_2d=True)
    m = x.mean(axis=1)
    e = proc.env_rms(m, sr, 0.05)
    pk = e.max(); ipk = int(np.argmax(e))
    o = proc.onset(x, sr, -45)
    fl = proc.noise_floor(m, sr)
    ts = []
    for d in (30, 40, 50, 60):
        th = pk * 10**(-d/20)
        idx = np.where(e[ipk:] > th)[0]
        t = (ipk + idx[-1]) / sr if len(idx) else None
        ts.append(t if t is not None and th > fl * 1.5 else None)
    rows.append((os.path.basename(p), o / sr * 1000, db(abs(x[0]).max() / np.abs(x).max()), len(x) / sr, *ts, db(fl / np.abs(m).max())))
for r in rows:
    f = lambda v: '  -  ' if v is None else '%5.2f' % v
    print('%-48s onset %6.1f ms first %6.1f dB len %5.2f  t30 %s t40 %s t50 %s t60 %s floor %.0f' % (r[0], r[1], r[2], r[3], f(r[4]), f(r[5]), f(r[6]), f(r[7]), r[8]))
