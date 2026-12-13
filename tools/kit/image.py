"""Where each piece sits in the overheads: L/R level (dB, first 15 ms after onset, 500 Hz-10 kHz) and arrival
difference (ms, envelope cross-correlation; + means left hears it first).  python -I image.py"""
import sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, correlate, hilbert
sys.path.insert(0, os.path.dirname(__file__))
import src
B = butter(4, [500, 10000], 'bandpass', fs=44100, output='sos')
PIECES = [('36', 'Center'), ('38', 'Center'), ('40', 'Center'), ('37', 'Sidestick'), ('48', 'Center'), ('47', 'Center'),
          ('45', 'Center'), ('43', 'Center'), ('41', 'Center'), ('42', 'Closed'), ('44', 'Pedal'), ('49', 'Open'),
          ('51', 'Bow'), ('53', 'Bell'), ('55', 'Edge'), ('57', 'Edge'), ('54', 'Edge'), ('50', 'Edge')]
for key, lab in PIECES:
    p = src.piece(key, lab)
    lvl, itd = [], []
    for lay in list(p)[-2:]:
        for t in (1, 2, 3):
            if t not in p[lay]:
                continue
            for m, f, g, pan, tune in p[lay][t]:
                if m != 'OH':
                    continue
                x = sf.read(f, always_2d=True)[0]
                y = sosfiltfilt(B, x, axis=0)
                e = np.abs(y).max(axis=1)
                on = int(np.argmax(e > e.max() * 0.1))
                w = y[max(0, on - 20):on + 660]
                lvl.append(10 * np.log10((w[:, 0] ** 2).sum() / (w[:, 1] ** 2).sum()))
                el, er = np.abs(hilbert(w[:, 0])), np.abs(hilbert(w[:, 1]))
                c = correlate(er - er.mean(), el - el.mean(), mode='full')
                lags = np.arange(-len(el) + 1, len(er))
                sel = np.abs(lags) < 200
                itd.append(lags[sel][np.argmax(c[sel])] / 44.1)
    print(f'{key} {lab:9s} OH L-R {np.median(lvl):+5.1f} dB   L earlier by {np.median(itd):+5.2f} ms')
