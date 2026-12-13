"""Measure every Salamander attack recording and release recording; write a CSV.
python -I analyse.py <folder of wavs> <out.csv> [attack|rel]"""
import csv, os, re, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pianolib as P

SRC = sys.argv[1]

def one(fn):
    p = os.path.join(SRC, fn)
    x, sr = P.read(p)
    pk = np.abs(x).max()
    on, first, nz = P.onset(x, sr)
    fl = P.noise_floor(x, sr)
    row = dict(file=fn, sr=sr, ch=x.shape[1], secs=round(len(x) / sr, 3), peak_db=round(P.db(pk), 2),
               onset_ms=round(on / sr * 1000, 2), rise_ms=round((first - on) / sr * 1000, 2),
               pre_noise_db=round(P.db(nz), 1), floor_db=round(P.db(fl), 1),
               first_db=round(P.db(np.abs(x[0]).max()) - P.db(pk), 1),
               last_db=round(P.db(np.abs(x[-1]).max()) - P.db(pk), 1),
               dc_db=round(P.db(abs(x.mean())), 1))
    m = re.match(r'([A-G]#?\d)v(\d+)\.(wav|flac)$', fn)
    if m:
        midi = P.note_of(m.group(1)); v = int(m.group(2))
        row.update(note=midi, name=m.group(1), layer=v)
        row['lufs400'] = round(P.loudness(x, sr, on, on + int(0.4 * sr)), 2)
        row['lufs1500'] = round(P.loudness(x, sr, on, on + int(1.5 * sr)), 2)
        row['centroid300'] = round(P.centroid(x, sr, on, int(0.3 * sr)), 1)
        mono = x.mean(axis=1)
        X = np.abs(np.fft.rfft(mono)) ** 2
        f = np.fft.rfftfreq(len(mono), 1 / sr)
        row['sub20_db'] = round(10 * np.log10(X[(f > 0.5) & (f < 20)].sum() / X[f >= 20].sum()), 1)
        lo = min(0.5 * P.hz(midi), 100.0)
        row['under_note_db'] = round(10 * np.log10(X[(f >= 20) & (f < lo)].sum() / X[f >= lo].sum()), 1) if lo > 20 else ''
        d = P.decay_times(x, sr, on)
        row.update(t20=d[20], t40=d[40], t60=d[60])
        st = on + int((0.12 if midi < 84 else 0.05) * sr)
        r = P.pitch_fit(x, sr, midi, st)
        if r:
            row.update(f1=round(r['f1'], 4), cents=round(P.cents(r['f1'], P.hz(midi)), 2), B=f"{r['B']:.3g}",
                       partials=' '.join(str(n) for n, _, _ in r['used']))
            # the 2nd overtone alone, as a tuner reads a bass note by its octave
            two = [f for n, f, _ in r['used'] if n == 2]
            row['cents_p2'] = round(P.cents(two[0] / 2, P.hz(midi)), 2) if two else ''
    else:
        m = re.match(r'rel(\d+)\.(wav|flac)$', fn)
        if m:
            row.update(note=20 + int(m.group(1)), layer='rel')
            row['lufs400'] = round(P.loudness(x, sr, on, on + int(0.4 * sr)), 2)
    return row

if __name__ == '__main__':
    kind = sys.argv[3] if len(sys.argv) > 3 else 'attack'
    pat = r'^[A-G]#?\dv\d+\.(wav|flac)$' if kind == 'attack' else r'^rel\d+\.(wav|flac)$'
    fs = sorted(f for f in os.listdir(SRC) if re.match(pat, f))
    with Pool(16) as pool:
        rows = pool.map(one, fs, chunksize=4)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(sys.argv[2], 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r.get('note', 0), str(r.get('layer')))):
            w.writerow(r)
    print(len(rows), 'measured')
