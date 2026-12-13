"""Clicks in a song's render that no note's start explains: a sample whose second difference is over
9x the RMS of it over the 20 ms around (and over -60 dBFS), more than 25 ms after every note start.
Also the peak, and how many notes sound at once at most. python -I songcheck.py <song> <render.wav>"""
import json, os, sys
import numpy as np
import soundfile as sf
song, wav = sys.argv[1], sys.argv[2]
arr = json.load(open(os.path.join(song, 'data', 'arrangement.json')))
tempo = sorted(arr['tempo'], key=lambda t: t['beat'])
def sec(beat):
    t, s = 0.0, 0.0
    for i, tp in enumerate(tempo):
        nb = tempo[i + 1]['beat'] if i + 1 < len(tempo) else 1e9
        if beat <= nb:
            return s + (beat - tp['beat']) * 60 / tp['bpm']
        s += (nb - tp['beat']) * 60 / tp['bpm']
    return s
notes = json.load(open(os.path.join(song, 'data', 'piano', 'notes.json')))['clips'][0]['notes']
starts = np.array(sorted(sec(n['start']) for n in notes))
ends = np.array(sorted(sec(n['start'] + n['length']) for n in notes))
x, sr = sf.read(wav, always_2d=True)
found = []
for ch in range(x.shape[1]):
    s = x[:, ch]
    d2 = np.abs(np.diff(s, 2))
    w = int(sr * 0.02)
    local = np.sqrt(np.convolve(d2 ** 2, np.ones(w) / w, mode='same')) + 1e-9
    hits = np.where((d2 / local > 9) & (d2 > 10 ** (-60 / 20)))[0]
    for h in hits:
        t = (h + 1) / sr
        k = np.searchsorted(starts, t)
        near = min([abs(t - starts[j]) for j in (k - 1, k) if 0 <= j < len(starts)] + [9])
        if not (t >= starts[max(0, k - 1)] - 0.002 and t - starts[max(0, k - 1)] < 0.025):
            found.append((round(t, 3), ch, round(float(d2[h] / local[h]), 1)))
# notes sounding at once (to their end plus the 0.35 s release)
ev = sorted([(sec(n['start']), 1) for n in notes] + [(sec(n['start'] + n['length']) + 0.35, -1) for n in notes])
cur = most = 0
for _, d in ev:
    cur += d; most = max(most, cur)
pk = np.abs(x).max()
print(f"{os.path.basename(wav)}: {len(x)/sr:.1f} s, peak {20*np.log10(pk):.1f} dBFS, {len(notes)} notes, at most {most} sounding at once; "
      f"{len(found)} clicks no note start explains" + (': ' + ', '.join(f'{t}s ch{c} {r}x' for t, c, r in found[:10]) if found else ''))
