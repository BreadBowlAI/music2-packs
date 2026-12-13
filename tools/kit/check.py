"""Check the renders by numbers (no one here can hear).

    python -I check.py <kit folder>

Per part (renders/<part>.wav, the hits at the times songs/pieces/segments.json gives): each hit's peak, loudness
and brightness by velocity; the four hits at one velocity against each other; clicks away from the hits; DC.
Then the choke, the repeats, the groove (and the same notes split over five instruments), silence at the end,
and each part's spectrum against the source's own mix of the same hits.
"""
import json
import math
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, correlate

K = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(K, 'tools'))
import build  # noqa: E402
import src  # noqa: E402

R = 48000


def db(x):
    return 10 * math.log10(x + 1e-30)


def kloud(seg):
    k = build.kweight(seg)
    return db((k ** 2).sum(axis=1).mean()) - 0.691


def centroid(seg):
    m = seg.mean(axis=1)[:int(0.15 * R)]
    S = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    f = np.fft.rfftfreq(len(m), 1 / R)
    return float((S * f).sum() / (S.sum() + 1e-30))


def clicks(x, onsets, guard=0.004):
    """The worst sample-to-sample jump away from the hits' starts, against the jumps around it (x times)."""
    d2 = np.abs(np.diff(x, n=2, axis=0)).max(axis=1)
    mask = np.ones(len(d2), bool)
    for t in onsets:
        a = max(0, int((t - 0.001) * R))
        mask[a:int((t + guard) * R)] = False
    w = int(0.005 * R)
    loc = np.convolve(d2, np.ones(w) / w, mode='same') + 1e-9
    ratio = d2 / loc
    ratio[~mask] = 0
    ratio[d2 < 10 ** (-70 / 20)] = 0  # a jump under -70 dBFS can't be heard as a click
    i = int(np.argmax(ratio))
    return float(ratio[i]), i / R, 20 * math.log10(d2[i] + 1e-12)


def parts():
    segs = json.load(open(os.path.join(K, 'songs/pieces/segments.json')))
    rows = []
    for s in segs:
        x, sr = sf.read(os.path.join(K, 'renders', s['part'] + '.wav'), always_2d=True)
        assert sr == R
        gap = s['gap_s']
        hits = []
        for i, v in enumerate(s['vels']):
            a = int(i * gap * R)
            seg = x[a:a + int(min(gap, 0.4) * R)]
            hits.append({'vel': v, 'peak': 20 * math.log10(np.abs(seg).max() + 1e-12), 'loud': kloud(seg),
                         'bright': centroid(seg), 'seg': seg})
        sweep = hits[:7]
        same = hits[7:]
        mono = all(b['loud'] > a['loud'] for a, b in zip(sweep, sweep[1:]))
        brighter = sweep[-1]['bright'] > sweep[0]['bright']
        # the same velocity: how alike two hits are (1 = the same recording), and their loudness spread
        cor = []
        for i in range(len(same)):
            for j in range(i + 1, len(same)):
                a, b = same[i]['seg'][:int(0.15 * R)].mean(axis=1), same[j]['seg'][:int(0.15 * R)].mean(axis=1)
                c = correlate(a, b, mode='full')
                cor.append(float(np.abs(c).max() / (np.sqrt((a ** 2).sum() * (b ** 2).sum()) + 1e-30)))
        onsets = [i * gap for i in range(len(s['vels']))]
        cr, ct, cl = clicks(x, onsets)
        dc = float(np.abs(x.mean(axis=0)).max())
        rows.append((s['part'], sweep, same, mono, brighter, max(cor), cr, ct, cl, dc))
        print(f"{s['part']:11s} peak {sweep[0]['peak']:6.1f} .. {sweep[-1]['peak']:5.1f} dBFS  loud by vel " +
              ' '.join(f"{h['loud']:5.1f}" for h in sweep) + f"  rising {'yes' if mono else 'NO'}"
              f"  bright {sweep[0]['bright']:5.0f}->{sweep[-1]['bright']:5.0f} Hz"
              f"  same vel: max corr {max(cor):.3f}, loud spread {max(h['loud'] for h in same) - min(h['loud'] for h in same):.1f} dB"
              f"  worst jump {cr:4.1f}x ({cl:.0f} dBFS at {ct:.2f} s)  DC {dc:.1e}")
    return rows


def choke():
    x, _ = sf.read(os.path.join(K, 'renders/choke.wav'), always_2d=True)
    hp = butter(4, 2000, 'highpass', fs=R, output='sos')
    y = sosfilt(hp, x, axis=0)

    def e(t0, t1):
        return db((y[int(t0 * R):int(t1 * R)] ** 2).sum(axis=1).mean())
    beat = 0.5
    w0, w1 = 0.15, 0.6
    alone = e(1 * beat + w0, 1 * beat + w1)
    res = {'open hat ringing (alone)': alone}
    for name, t in [('open, stopped by closed', 8), ('open, stopped by foot', 16), ('half open, stopped by closed', 24)]:
        res[name] = e((t + 1) * beat + w0, (t + 1) * beat + w1)
    res['closed hat alone'] = e(32 * beat + w0, 32 * beat + w1)
    res['foot hat alone'] = e(36 * beat + w0, 36 * beat + w1)
    # how fast the open hat falls when the closed hat lands: its level 1 ms before vs 6 ms after (2-16 kHz)
    t = 9 * beat
    before, after = e(t - 0.011, t - 0.001), e(t + 0.006, t + 0.016)
    print('choke, level 150-600 ms after the closing hit (above 2 kHz; the open hat alone: the same time after its start + 0.5 s):')
    for k, v in res.items():
        print(f'  {k:30s} {v:6.1f} dB')
    return res


def repeats():
    x, _ = sf.read(os.path.join(K, 'renders/repeats.wav'), always_2d=True)
    out = {}
    for j, name in enumerate(['kick', 'snare', 'closed hat']):
        segs = [x[int((j * 24 + i * 2) * 0.5 * R):][:int(0.2 * R)].mean(axis=1) for i in range(10)]
        same = 0
        worst = 0
        least = 999.0
        for a in range(10):
            for b in range(a + 1, 10):
                cc = correlate(segs[a], segs[b])
                c = float(np.abs(cc).max() / np.sqrt((segs[a] ** 2).sum() * (segs[b] ** 2).sum()))
                worst = max(worst, c)
                same += c > 0.99999
                # the two takes lined up, scaled to match: what is left of their difference, under the hit (dB)
                lag = int(np.argmax(np.abs(cc))) - (len(segs[b]) - 1)
                sb = np.roll(segs[b], lag)
                g = (segs[a] * sb).sum() / (sb ** 2).sum()
                least = min(least, 10 * np.log10(((segs[a] - g * sb) ** 2).sum() / (segs[a] ** 2).sum()))
        louds = [kloud(np.c_[s, s]) for s in segs]
        out[name] = (worst, same, max(louds) - min(louds), least)
        print(f'repeats, {name:10s}: 10 hits at velocity 0.7, the most alike pair corr {worst:.3f} (their difference {least:.1f} dB under the hit), identical pairs {same}, loudness spread {max(louds) - min(louds):.1f} dB')
    return out


def groove():
    a, _ = sf.read(os.path.join(K, 'renders/groove.wav'), always_2d=True)
    b, _ = sf.read(os.path.join(K, 'renders/groove-split.wav'), always_2d=True)
    n = min(len(a), len(b))
    diff = 20 * math.log10(np.abs(a[:n] - b[:n]).max() + 1e-12)
    tail = a[-int(0.3 * R):]
    j = json.load(open(os.path.join(K, 'renders/groove.listen.json')))['mix']
    onsets = []
    notes = json.load(open(os.path.join(K, 'songs/groove/data/drums/notes.json')))['clips'][0]['notes']
    onsets = [n_['start'] * 60 / 96 for n_ in notes]
    cr, ct, cl = clicks(a, onsets)
    print(f"groove: {j['lufs']} LUFS, true peak {j['true_peak']} dBFS, crest {j['crest']} dB; the split version differs by at most {diff:.1f} dBFS;"
          f" last 0.3 s {20 * math.log10(np.abs(tail).max() + 1e-12):.1f} dBFS; DC {np.abs(a.mean(axis=0)).max():.1e}; worst jump away from hits {cr:.1f}x at {ct:.3f} s")


BANDS = [31.5 * 2 ** (i / 3) for i in range(28)]  # 31.5 Hz .. 16 kHz, third octaves


def bands(x, sr):
    m = x.mean(axis=1) if x.ndim == 2 else x
    S = np.abs(np.fft.rfft(m, 1 << 20)) ** 2
    f = np.fft.rfftfreq(1 << 20, 1 / sr)
    out = []
    for c in BANDS:
        sel = (f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))
        out.append(S[sel].sum())
    return np.array(out)


def spectra():
    """Each part's spectrum (all its hits) against the source SFZ's own mix of the same hits, gains as the SFZ."""
    hits = json.load(open(os.path.join(K, 'stage/hits.json')))['hits']
    print('spectrum against the source\'s own mix (third octaves 40 Hz-16 kHz, both scaled to the same total):')
    worst = {}
    for piece, ((key, label), _, _) in build.PIECES.items():
        p = src.piece(key, label)
        mine = np.zeros(len(BANDS))
        theirs = np.zeros(len(BANDS))
        sump = np.zeros(len(BANDS))
        for li, (lay, takes) in enumerate(p.items(), 1):
            for take in (1, 4, 7):
                if take not in takes:
                    continue
                f = os.path.join(K, 'stage', hits[f'{piece}/{piece}_v{li}_{take:02d}.flac']['file'])
                z, sr = sf.read(f, always_2d=True)
                mine += bands(z, sr) / len(z)
                mix = None
                for mic, fn, g, pan, tune in takes[take]:
                    x, sr0 = sf.read(fn, always_2d=True)
                    y = build.stereo(x, pan) * 10 ** (g / 20)
                    sump += bands(y, sr0) / len(y)
                    mix = y if mix is None else (np.pad(mix, ((0, max(0, len(y) - len(mix))), (0, 0))) + np.pad(y, ((0, max(0, len(mix) - len(y))), (0, 0))))
                if tune:
                    mix = build.to_rate(mix, tune)
                    sr0 = build.RATE
                theirs += bands(mix, sr0) / len(mix)
        lo = 1  # from 40 Hz
        a = 10 * np.log10(mine[lo:] / mine[lo:].sum())
        b = 10 * np.log10(theirs[lo:] / theirs[lo:].sum())
        c = 10 * np.log10(theirs[lo:] / theirs[lo:].sum()) - 10 * np.log10(sump[lo:] / sump[lo:].sum())
        d = a - b
        k = int(np.argmax(np.abs(d)))
        worst[piece] = float(np.abs(d).max())
        print(f'  {piece:11s} largest difference {d[k]:+5.1f} dB at {BANDS[lo + k]:7.0f} Hz; mean |diff| {np.abs(d).mean():.2f} dB;'
              f' the source\'s mics summed vs their powers summed, lowest band below 500 Hz {c[:12].min():+5.1f} dB')
    return worst


if __name__ == '__main__':
    parts()
    choke()
    repeats()
    groove()
    spectra()
