"""Polarity and delay for each close mic, by the sum: the 40-800 Hz energy of the whole default mix over a hit's
first 80 ms, with that mic flipped or not and delayed 0 to 3.5 ms, the other mics as the SFZ has them.
python -I phase.py <src key> <label>"""
import sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(__file__))
import src

BAND = butter(4, [40, 800], 'bandpass', fs=44100, output='sos')
W = int(0.08 * 44100)
OHONLY = os.environ.get("OHONLY") == "1"
CLOSE = ('kick-in', 'kick-sub', 'snare-top1', 'snare-top2', 'snare-bottom', 'tom', 'hat', 'ride')


def stereo(x, pan):
    if x.shape[1] == 2:
        return x
    a = (pan + 1) * np.pi / 4
    return np.c_[x[:, 0] * np.cos(a), x[:, 0] * np.sin(a)]


def hits(key, label, takes=(1, 2, 3, 4, 5)):
    p = src.piece(key, label)
    for lay in list(p)[-3:]:
        for t in takes:
            if t in p[lay]:
                yield {m: (stereo(sf.read(f, always_2d=True)[0][:W + 200], pan) * 10 ** (g / 20)) for m, f, g, pan, tune in p[lay][t]}


def energy(mix):
    y = sosfiltfilt(BAND, mix, axis=0)
    return float((y ** 2).sum())


if __name__ == '__main__':
    key, label = sys.argv[1], sys.argv[2]
    H = list(hits(key, label))
    mics = [m for m in H[0] if m in CLOSE]
    for m in mics:
        scores = {}
        for s in (1, -1):
            for d in range(0, 156, 11):  # 0..3.5 ms
                tot = 0.0
                for h in H:
                    mix = sum(v[:W] for k, v in h.items() if k != m and (k in CLOSE or k == "OH" or not OHONLY))
                    x = np.roll(h[m], d, axis=0)
                    x[:d] = 0
                    tot += energy(mix + s * x[:W])
                scores[(s, d)] = 10 * np.log10(tot)
        base = scores[(1, 0)]
        best = max(scores, key=scores.get)
        flip0 = scores[(-1, 0)]
        print(f'{m:13s} as is {base:7.2f}  flipped {flip0 - base:+5.2f} dB  best: polarity {best[0]:+d} delay {best[1]/44.1:4.2f} ms ({scores[best] - base:+5.2f} dB)')
