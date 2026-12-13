"""Each mic's share of a hit's energy in the default mix: all of it, the first 30 ms, and after 100 ms.
python -I shares.py"""
import sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import src
for key, lab in [('36', 'Center'), ('38', 'Center'), ('48', 'Center'), ('41', 'Center'), ('42', 'Closed'), ('49', 'Open'), ('51', 'Bow'), ('55', 'Edge')]:
    p = src.piece(key, lab)
    lay = list(p)[-2]
    acc = {}
    for t in (1, 2, 3):
        for m, f, g, pan, tune in p[lay][t]:
            x = sf.read(f, always_2d=True)[0] * 10 ** (g / 20)
            e = (x ** 2).sum(axis=1)
            a = acc.setdefault(m, np.zeros(3))
            a += [e.sum(), e[:1323].sum(), e[4410:].sum()]
    tot = sum(acc.values())
    print(f'{key} {lab:7s} ' + '  '.join(f'{m}:{100*v[0]/tot[0]:3.0f}/{100*v[1]/tot[1]:3.0f}/{100*v[2]/tot[2]:3.0f}' for m, v in acc.items()) + f'   tail/early {10*np.log10(tot[2]/tot[1]):+.1f} dB')
