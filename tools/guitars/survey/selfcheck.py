"""How consistent each pitch estimator is: measure a file, play it retuned by that (resampled), measure again;
the second reading should be 0. Also played a semitone down, as a neighbouring key plays it."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc, wavlib, sources2 as S

def resample(m, cents):
    sp = 2 ** (cents / 1200)
    t = np.arange(int((len(m) - 1) / sp)) * sp
    return np.interp(t, np.arange(len(m)), m)

def est_A(m, sr, f0, o, skip, L):
    return wavlib.note_pitch2(m[:, None], sr, f0, o, L, skip)[0]

def est_B(m, sr, f0, o, skip, L):
    w = max(0.15, 8 / f0)
    t = o + skip
    vals = []
    while t + w <= o + skip + L + 1e-9 and int((t + w) * sr) <= len(m):
        seg = m[int(t * sr): int((t + w) * sr)]
        f = wavlib.harmonic_pitch(seg, sr, f0, 0, w, span=80)
        if f:
            g = wavlib.harmonic_pitch(seg, sr, f, 0, w, span=12, tol=8)
            if g:
                vals.append((wavlib.cents(g, f0), float((seg ** 2).mean())))
        t += w / 2
    if not vals:
        return None
    v = np.array([q[0] for q in vals]); ww = np.array([q[1] for q in vals])
    med = np.average(v, weights=ww)
    keep = np.abs(v - med) < 20
    return float(np.average(v[keep], weights=ww[keep])) if keep.any() else float(med)

def est_C(m, sr, f0, o, skip, L):
    w = max(0.1, 6 / f0)
    t = o + skip
    vals = []
    while t + w <= o + skip + L + 1e-9:
        a = int(t * sr)
        seg = m[a: a + int(w * sr) + int(sr / wavlib.hz(69 + 12 * np.log2(f0 / 440) - 2))]
        y = wavlib.yin(seg, sr, fmin=f0 * 2 ** (-1.5 / 12), fmax=f0 * 2 ** (1.5 / 12))
        if y:
            vals.append((wavlib.cents(y, f0), float((seg ** 2).mean())))
        t += w / 2
    if not vals:
        return None
    v = np.array([q[0] for q in vals]); ww = np.array([q[1] for q in vals])
    return float(np.average(v, weights=ww))

files = []
for r in S.fashionbass():
    if r['trigger'] == 'attack' and r['note'] in (26, 29, 32, 41) and r['layer'] in (2, 5) and r['rr'] <= 2:
        files.append((r['src'], r['note']))
for r in S.meatbass():
    if r['note'] in (36, 45, 21) and r['layer'] in (1, 4) and r['rr'] <= 2:
        files.append((r['src'], r['note']))
for r in S.ganjo()[:6]:
    files.append((r['src'], r['note']))
for r in S.meta('nylon'):
    if r['string'] == 'LowE' and r['note'] in (42, 43) or (r['string'] == 'HighE' and r['note'] in (80, 83)):
        files.append((r['src'], r['note']))
skip, L = float(sys.argv[1]), float(sys.argv[2])
def est_D(m, sr, f0, o, skip, L):
    return wavlib.note_pitch4(m[:, None], sr, f0, o, L, skip)[0]

res = {k: [] for k in 'ACD'}
for p, n in files:
    x, sr = proc.read(p); m = x.mean(axis=1); o = proc.onset(x, sr) / sr
    f0 = wavlib.hz(n)
    row = []
    for k, fn in (('A', est_A), ('C', est_C), ('D', est_D)):
        c = fn(m, sr, f0, o, skip, L)
        if c is None:
            row.append(f"{k}: -"); continue
        y = resample(m, -c)
        c2 = fn(y, sr, f0, o * 2 ** (c / 1200), skip, L)
        y3 = resample(m, -c - 100)
        c3 = fn(y3, sr, wavlib.hz(n - 1), o * 2 ** ((c + 100) / 1200), skip, L)
        res[k].append((abs(c2) if c2 is not None else 99, abs(c3) if c3 is not None else 99))
        row.append(f"{k}: {c:+6.1f} -> {c2 if c2 is None else round(c2, 1):>5} / {c3 if c3 is None else round(c3, 1):>5}")
    print(f"{os.path.basename(p)[-26:]:26s} " + '   '.join(row))
for k, v in res.items():
    v = np.array(v)
    print(k, 'residual at its key: median %.1f max %.1f; a semitone down: median %.1f max %.1f' % (np.median(v[:, 0]), v[:, 0].max(), np.median(v[:, 1]), v[:, 1].max()))
