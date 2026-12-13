"""Each close mic's delay and polarity against the overheads, from many hits of a piece.
Delay: cross-correlation of the 2-10 kHz envelopes (the stick's click, blind to polarity and ringing).
Polarity: the sign of the 40-600 Hz correlation at that delay.
python -I align.py <src key> <label>   (prints per mic: median delay in samples at 44.1 kHz, polarity votes)"""
import sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, correlate, hilbert
sys.path.insert(0, os.path.dirname(__file__))
import src

HI = butter(4, [2000, 10000], 'bandpass', fs=44100, output='sos')
LO = butter(4, [40, 600], 'bandpass', fs=44100, output='sos')
W = 4410  # the first 100 ms


def env(x):
    return np.abs(hilbert(sosfiltfilt(HI, x)))


def measure(key, label, takes=(1, 2, 3, 4)):
    p = src.piece(key, label)
    res = {}
    for lay in list(p)[-3:]:
        for t in takes:
            if t not in p[lay]:
                continue
            mics = {m: sf.read(f, always_2d=True)[0] for m, f, g, pan, tune in p[lay][t]}
            if 'OH' not in mics:
                continue
            oh = mics['OH'].mean(axis=1)[:W]
            eo, lo_oh = env(oh), sosfiltfilt(LO, oh)
            for m, x in mics.items():
                if m in ('OH',):
                    continue
                xm = x.mean(axis=1)[:W]
                em = env(xm)
                c = correlate(eo - eo.mean(), em - em.mean(), mode='full')
                lags = np.arange(-W + 1, W)
                sel = (lags >= -700) & (lags <= 700)
                lag = int(lags[sel][np.argmax(c[sel])])
                lx = sosfiltfilt(LO, xm)
                sh = np.roll(lx, lag) if lag >= 0 else np.roll(lx, lag)
                pol = float(np.sum(lo_oh * sh) / (np.sqrt(np.sum(lo_oh ** 2) * np.sum(sh ** 2)) + 1e-20))
                res.setdefault(m, []).append((lag, pol))
    return res


if __name__ == '__main__':
    r = measure(sys.argv[1], sys.argv[2])
    for m, v in r.items():
        lags = [a for a, b in v]
        pols = [b for a, b in v]
        print(f'{m:13s} delay median {np.median(lags):+6.0f} smp ({np.median(lags)/44.1:+5.2f} ms) spread {np.percentile(lags,25):+.0f}..{np.percentile(lags,75):+.0f}  lowband corr median {np.median(pols):+.2f} (+:{sum(p>0 for p in pols)} -:{sum(p<0 for p in pols)})')
