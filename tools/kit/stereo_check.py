"""Where each piece sits in the finished mix: L-R level of the first 60 ms (200 Hz-8 kHz), and the side/mid
ratio. python -I stereo_check.py <stage>"""
import json, os, sys, collections
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
B = butter(4, [200, 8000], 'bandpass', fs=48000, output='sos')
st = sys.argv[1]
h = json.load(open(os.path.join(st, 'hits.json')))['hits']
d = collections.defaultdict(list)
for k, v in h.items():
    if v['layer'] == max(x['layer'] for x in h.values() if x['piece'] == v['piece']):
        x = sf.read(os.path.join(st, v['file']))[0]
        y = sosfilt(B, x[:2880], axis=0)
        L, R = (y[:, 0] ** 2).sum(), (y[:, 1] ** 2).sum()
        M, S = ((y[:, 0] + y[:, 1]) ** 2).sum(), ((y[:, 0] - y[:, 1]) ** 2).sum()
        d[v['piece']].append((10 * np.log10(L / R), 10 * np.log10(S / M)))
for p, v in d.items():
    a = np.array(v)
    pos = np.median(a[:, 0])
    print(f'{p:11s} L-R {pos:+5.1f} dB ({"left" if pos > 1 else "right" if pos < -1 else "centre"})  side/mid {np.median(a[:, 1]):+5.1f} dB')
