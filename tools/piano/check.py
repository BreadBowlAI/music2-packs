"""Measure a probe render note by note: onset, peak, loudness (first 0.4 s), brightness, pitch (the
overtone fit, against equal temperament), and clicks (a jump in the second difference far above
the sound around it). python -I check.py <render.wav> <notes.json> <keys|layers> <out.csv>"""
import csv, json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pianolib as P

wav, notes_p, which, out = sys.argv[1:5]
x, sr = P.read(wav)
notes = json.load(open(notes_p))[which]
bpm = 60.0

def clicks(seg, sr):
    """Worst ratio of a sample's |second difference| to the RMS of it over the 20 ms around."""
    worst = 0.0
    where = None
    for ch in range(seg.shape[1]):
        s = seg[:, ch]
        d2 = np.abs(np.diff(s, 2))
        w = int(sr * 0.02)
        local = np.sqrt(np.convolve(d2 ** 2, np.ones(w) / w, mode='same')) + 1e-9
        ratio = np.where(d2 > 10 ** (-70 / 20), d2 / local, 0)
        i = int(np.argmax(ratio))
        if ratio[i] > worst:
            worst, where = float(ratio[i]), i
    return worst, where

rows = []
for (k, st, ln, vel) in notes:
    a = int(st * 60 / bpm * sr)
    b = int((st + ln) * 60 / bpm * sr)
    seg = x[a: a + int(0.5 * sr)]
    m = np.abs(seg).max(axis=1)
    pk = m.max()
    on = a + int(np.argmax(m > pk * 10 ** (-40 / 20)))
    full = x[a: b + int(0.9 * sr)]
    row = dict(key=k, name=P.name(k), vel=vel, onset_ms=round((on - a) / sr * 1000, 2),
               peak_db=round(P.db(np.abs(full).max()), 2),
               lufs400=round(P.loudness(x, sr, on, on + int(0.4 * sr)), 2),
               centroid=round(P.centroid(x, sr, on, int(0.3 * sr)), 0))
    st_, ln_ = P.pitch_window(k, sr)
    r = P.pitch_fit(x, sr, k, on + st_, length=min(ln_, b - on - st_))
    row['cents'] = round(P.cents(r['f1'], P.hz(k)), 2) if r else ''
    row['partials'] = len(r['used']) if r else 0
    # clicks: at the start (first 30 ms), and from the note's end to 0.9 s after
    c1, _ = clicks(x[a: a + int(0.03 * sr)], sr)
    c2, w2 = clicks(x[b - int(0.01 * sr): b + int(0.9 * sr)], sr)
    row['click_start'] = round(c1, 1)
    row['click_end'] = round(c2, 1)
    # what is left 1 s after the note's end (the release, then the key-up sound, done)
    row['after_db'] = round(P.db(np.abs(x[b + int(0.95 * sr): b + int(1.0 * sr)]).max() + 1e-12), 1)
    rows.append(row)
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(len(rows), 'notes measured ->', out)
