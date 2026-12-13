"""Each kept recording's overtone levels (partials 1-10, dB against their sum, 0.05-0.55 s after the
onset), against the median of the same layer's zones either side (two each way): which overtones
are missing (a recording whose partial is far weaker than its neighbours', as C3's 4th and F#3's
1st in Salamander). python -I partials.py <source folder> <ext> [--apply-list out.json]"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pianolib as P
SRC, EXT = sys.argv[1], sys.argv[2]
LAYERS = [1, 2, 4, 6, 9, 12, 14, 16]
NOTES = list(range(21, 109, 3))
K = 10

def prof(job):
    n, v = job
    x, sr = P.read(os.path.join(SRC, f"{P.name(n)}v{v}.{EXT}"))
    on, _, _ = P.onset(x, sr)
    r = P.pitch_fit(x, sr, n, on + int(0.05 * sr), int(0.5 * sr), max_partials=K)
    out = {}
    if r:
        # level of every partial at its fitted place, found or not (a missing one reads low)
        seg = x[on + int(0.05 * sr): on + int(0.55 * sr)].mean(axis=1)
        nfft = 1 << int(math.ceil(math.log2(len(seg) * 8)))
        X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
        for k in range(1, K + 1):
            fk = k * r['f0'] * math.sqrt(1 + r['B'] * k * k)
            if fk > 9000:
                break
            lo, hi = int(fk * 2 ** (-25 / 1200) * nfft / sr), int(fk * 2 ** (25 / 1200) * nfft / sr) + 1
            out[k] = (fk, float(X[lo:hi].max()))
        tot = sum(a * a for _, a in out.values())
        out = {k: (f, 10 * math.log10(a * a / tot)) for k, (f, a) in out.items()}
    return (n, v), out

if __name__ == '__main__':
    jobs = [(n, v) for n in NOTES for v in LAYERS]
    with Pool(16) as pool:
        P_ = dict(pool.map(prof, jobs, chunksize=2))
    fixes = {}
    for v in LAYERS:
        for i, n in enumerate(NOTES):
            if n < 33 or n > 96:
                continue
            nb = [NOTES[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(NOTES)]
            me = P_[(n, v)]
            for k, (fk, lv) in me.items():
                ref = [P_[(m, v)][k][1] for m in nb if k in P_[(m, v)]]
                if len(ref) < 3:
                    continue
                d = float(np.median(ref)) - lv
                if d > 10:
                    fixes.setdefault(f"{n},{v}", []).append([k, round(fk, 2), round(d, 1)])
    for key, fx in sorted(fixes.items(), key=lambda kv: tuple(map(int, kv[0].split(',')))):
        n, v = map(int, key.split(','))
        print(f"{P.name(n)} v{v}: " + ', '.join(f"partial {k} ({f:.0f} Hz) {d:+.1f} dB under its neighbours" for k, f, d in fx))
    if '--apply-list' in sys.argv:
        # Restore only what is wrong in every layer of a note (a string or a microphone's null, not
        # how hard it was struck): a partial among the first four, over 10 dB under its neighbours'
        # in all 8 layers. Each recording gets a narrow boost there: its own deficit less 6 dB, at
        # most 12 dB.
        keep = {}
        for n in NOTES:
            for k in range(1, 5):
                ds = []
                for v in LAYERS:
                    hit = [f for f in fixes.get(f"{n},{v}", []) if f[0] == k]
                    ds.append(hit[0] if hit else None)
                if all(ds):
                    for v, (k_, fk, d) in zip(LAYERS, ds):
                        keep.setdefault(f"{n},{v}", []).append([k_, fk, round(min(d - 6, 12.0), 1)])
        print('restore:', ', '.join(f"{P.name(int(key.split(',')[0]))} v{key.split(',')[1]} partial {k} +{g} dB" for key, fx in keep.items() for k, _, g in fx))
        json.dump(keep, open(sys.argv[sys.argv.index('--apply-list') + 1], 'w'), indent=1)
