"""Does the mixdown lose any band to its mics cancelling? Per part: the mix's third-octave levels against the
sum of its mics' powers (same gains), over the loudest layer's first four takes. 0 dB: the mics add as
strangers; +3: in step; below 0: they cancel there.  python -I comb.py"""
import os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, src
BANDS = [31.5 * 2 ** (i / 3) for i in range(28)]


def bands(x, sr):
    m = x.mean(axis=1)
    S = np.abs(np.fft.rfft(m, 1 << 18)) ** 2
    f = np.fft.rfftfreq(1 << 18, 1 / sr)
    return np.array([S[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() for c in BANDS])
for piece, ((key, label), _, _) in build.PIECES.items():
    p = src.piece(key, label)
    lay = list(p)[-1]
    mixp = np.zeros(len(BANDS)); powp = np.zeros(len(BANDS)); srcp = np.zeros(len(BANDS))
    for take in (1, 2, 3, 4):
        if take not in p[lay]:
            continue
        mics = p[lay][take]
        mix = None
        for mic, f, g, pan, tune in mics:
            x, sr = sf.read(f, always_2d=True)
            y = build.stereo(x, pan) * 10 ** ((g + build.MIX['trim'].get(mic, 0.0)) / 20)
            if mic == 'OH':
                b = (build.MIX['oh_balance'] + build.MIX['oh_piece'].get(piece, 0.0)) / 2
                y = y * [10 ** (-b / 20), 10 ** (b / 20)]
            y = y[:int(1.0 * sr)]
            powp += bands(y[:, :1], sr) + bands(y[:, 1:], sr)
            mix = y if mix is None else mix + np.pad(y, ((0, len(mix) - len(y)), (0, 0)))
        mixp += bands(mix[:, :1], sr) + bands(mix[:, 1:], sr)
    d = 10 * np.log10(mixp[1:] / powp[1:])
    k = int(np.argmin(d))
    print(f'{piece:11s} lowest {d[k]:+5.1f} dB at {BANDS[1 + k]:6.0f} Hz; 40-250 Hz: ' + ' '.join(f'{v:+4.1f}' for v in d[:9]))
