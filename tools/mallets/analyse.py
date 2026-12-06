"""Measure a pack's demo render instrument by instrument, and cut each instrument's part into
renders/<pack>/<id>.wav: peak, the six lone notes' peaks and pitch (cents from their note), the chord's peak,
clicks, DC and silence at the end. From the first round's analyse.py.

    python -I analyse.py <pack> <render.wav>
"""
import json
import math
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402

WORK = os.path.dirname(HERE)
BPM = 120


def clicks(x, sr, skip, order=24, block_s=0.02, k=20.0):
    """Times of clicks: where a linear prediction of the sound (order 24, fitted on each 20 ms block) misses by
    over k times the block's usual miss. A step or a spike isn't predicted; a ringing bar is. Blocks within 40 ms
    after a time in `skip` (note starts: attacks are meant to be sudden) are left out."""
    from scipy.linalg import solve_toeplitz
    m = x.mean(axis=1)
    n = int(block_s * sr)
    out = []
    for i in range(order, len(m) - n, n):
        seg = m[i - order: i + n]
        if np.abs(seg).max() < 10 ** (-60 / 20):
            continue
        r = np.correlate(seg, seg, 'full')[len(seg) - 1: len(seg) + order]
        if r[0] <= 0:
            continue
        try:
            a = solve_toeplitz(r[:order] + 1e-9 * r[0], r[1:order + 1])
        except Exception:
            continue
        pred = np.convolve(seg, np.concatenate([[0], a]), 'full')[:len(seg)]
        e = (seg - pred)[order:]
        sigma = 1.4826 * np.median(np.abs(e)) + 1e-12
        j = int(np.argmax(np.abs(e)))
        if abs(e[j]) > k * sigma and abs(e[j]) > 10 ** (-66 / 20):
            t = (i + j) / sr
            if not any(-0.005 <= t - q < 0.04 for q in skip):
                out.append(t)
    return out


def main(pack, wav):
    song = os.path.join(WORK, 'songs', f'{pack}-demo')
    secs = json.load(open(os.path.join(song, 'sections.json')))
    x, sr = sf.read(wav, always_2d=True)
    od = os.path.join(WORK, 'renders', pack)
    os.makedirs(od, exist_ok=True)
    rows = []
    for s in secs:
        a, b = int(s['start'] * sr), int((s['start'] + s['seconds']) * sr)
        y = x[a:b]
        sf.write(os.path.join(od, s['id'] + '.wav'), y, sr, subtype='PCM_24')
        notes = s['notes']
        starts = sorted({n[1] * 60 / BPM for n in notes})
        ends = sorted({(n[1] + n[2]) * 60 / BPM for n in notes})
        peak = B.db(float(np.abs(y).max()))
        cl = clicks(y, sr, starts + (ends if s.get('releases') else []))
        tail = float(np.abs(y[-int(0.25 * sr):]).max())
        dc = float(y.mean())
        lone, cents = [], []
        for n, st, ln, v in notes:
            if sum(1 for o in notes if o[1] == st) > 1:
                continue
            t0 = st * 60 / BPM
            nxt = min([o[1] * 60 / BPM for o in notes if o[1] > st] + [s['seconds']])
            seg = y[int(t0 * sr): int(nxt * sr)]
            lone.append((B.mname(n), v, round(B.db(float(np.abs(seg).max())), 1)))
            if s.get('pitched'):
                c = B.pitch_of(seg, sr, 0, n, 'chime' if s.get('chime') else 'fund')
                cents.append((B.mname(n), None if c is None else round(c, 1)))
        ch = [o for o in notes if sum(1 for q in notes if q[1] == o[1]) > 1]
        chord = None
        if ch:
            t0 = ch[0][1] * 60 / BPM
            chord = round(B.db(float(np.abs(y[int(t0 * sr): int((t0 + 1.0) * sr)]).max())), 1)
        rows.append(dict(id=s['id'], peak=round(peak, 1), lone=lone, chord_peak=chord, cents=cents, dc=dc,
                         clicks=[round(c, 3) for c in cl], end=None if tail == 0 else round(B.db(tail), 1)))
        print(f"{s['id']:20s} peak {peak:6.1f} dBFS  chord(0.8) {chord}  lone notes {[p for _, _, p in lone]}  "
              f"cents {[c for _, c in cents]}  dc {dc:+.1e}  clicks {len(cl)} {[round(c, 2) for c in cl][:6]}  "
              f"end {'silent' if tail == 0 else f'{B.db(tail):.0f} dB'}")
    json.dump(rows, open(os.path.join(song, 'analysis.json'), 'w'), indent=1)
    print(f"whole render: peak {B.db(float(np.abs(x).max())):.1f} dBFS, {len(x) / sr:.1f} s")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
