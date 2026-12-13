"""Mix Naked Drums' microphones down to one stereo file per hit, at 48 kHz, trimmed and faded.

    python -I build.py <out folder> [piece ...]

For every piece (PIECES), layer and take: each mic at the gain and pan the source's own stereo SFZ gives it
('Stereo/Naked Drums.sfz', every mic layer on), then this mix's own choices (MIX): the far room and the
mid-side room turned down for a cleaner pop sound, the overheads' left/right balance evened so the snare sits
in the centre. Polarity and timing were checked against the overheads (tools/phase.py, tools/align.py) and
need no change. The toms the SFZ retunes (tom 3 -200 cents, tom 4 -70) are retuned here, in the file.
Writes <out>/samples/<piece>/<piece>_<layer>_<take>.flac (16-bit) and <out>/hits.json with each file's
measures.
"""
import json
import math
import os
import sys
from fractions import Fraction
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import src  # noqa: E402

RATE = 48000
SRC_RATE = 44100

# piece: source key and articulation, longest tail kept (s), fade-out (s)
PIECES = {
    'kick': (('36', 'Center'), 1.5, 0.3),
    'side-stick': (('37', 'Sidestick'), 1.0, 0.25),
    'snare': (('38', 'Center'), 1.8, 0.4),
    'snare-2': (('40', 'Center'), 1.8, 0.4),
    'hat-closed': (('42', 'Closed'), 1.0, 0.2),
    'hat-tight': (('39', 'Tight'), 0.8, 0.15),
    'hat-pedal': (('44', 'Pedal'), 0.7, 0.15),
    'hat-half': (('46', 'Half'), 1.8, 0.5),
    'hat-open': (('49', 'Open'), 3.0, 0.8),
    'tom-1': (('48', 'Center'), 2.2, 0.5),
    'tom-2': (('47', 'Center'), 2.2, 0.5),
    'tom-3': (('45', 'Center'), 2.2, 0.5),
    'tom-4': (('43', 'Center'), 2.2, 0.5),
    'tom-5': (('41', 'Center'), 2.2, 0.5),
    'ride': (('51', 'Bow'), 4.5, 1.5),
    'ride-bell': (('53', 'Bell'), 4.0, 1.3),
    'crash-1': (('55', 'Edge'), 5.0, 1.5),
    'crash-2': (('57', 'Edge'), 5.0, 1.5),
}

# This mix's choices, on top of the SFZ's defaults (dB).
MIX = {
    'trim': {'FR': -4.0, 'MS': -2.0,    # far rooms and the mid-side room down: cleaner, still a real room
             'hat': 6.0},               # the hi-hat's own mic up: crisper hats, placed left as the overheads have them
    'oh_balance': 1.4,                  # overheads: left down, right up by this much in all (snare in the centre)
    # the tight and pedal hats' overheads hear them nearer the middle than the other hats: moved left to join them
    'oh_piece': {'hat-tight': -3.0, 'hat-pedal': -2.0},
}
TAIL_DB = -60.0   # a hit ends where it has fallen this far under its peak (or at its longest)
PRE = 48          # frames kept before the attack (1 ms)
FADE_IN = 4       # at least this many frames fade in (0.08 ms): the recordings start right on the hit


def stereo(x, pan):
    """A mono mic placed at pan (-1..1), constant power, unity in the middle; a stereo pair as it is."""
    if x.shape[1] == 2:
        return x
    a = (pan + 1) * math.pi / 4
    return np.c_[x[:, 0] * math.cos(a), x[:, 0] * math.sin(a)] * math.sqrt(2)


def mix_hit(piece, mics):
    out = None
    for mic, f, g, pan, tune in mics:
        x, sr = sf.read(f, dtype='float64', always_2d=True)
        assert sr == SRC_RATE, (f, sr)
        y = stereo(x, pan) * 10 ** ((g + MIX['trim'].get(mic, 0.0)) / 20)
        if mic == 'OH':
            b = (MIX['oh_balance'] + MIX['oh_piece'].get(piece, 0.0)) / 2
            y = y * [10 ** (-b / 20), 10 ** (b / 20)]
        if out is None:
            out = y
        else:
            n = max(len(out), len(y))
            out = np.pad(out, ((0, n - len(out)), (0, 0))) + np.pad(y, ((0, n - len(y)), (0, 0)))
    return out, mics[0][4]


def to_rate(x, tune):
    """44.1 kHz to 48 kHz, lowered by `tune` cents (a negative tune makes it longer)."""
    target = RATE * 2 ** (-tune / 1200)
    fr = Fraction(target / SRC_RATE).limit_denominator(2000)
    return resample_poly(x, fr.numerator, fr.denominator, axis=0, window=('kaiser', 10.0))


def envelope(x, win):
    p = (x ** 2).sum(axis=1)
    k = np.ones(win) / win
    return 10 * np.log10(np.convolve(p, k, mode='same') + 1e-30)


def trim(y, longest, fade):
    a = np.abs(y).max(axis=1)
    peak = a.max()
    onset = int(np.argmax(a > peak * 10 ** (-40 / 20)))
    start = max(0, onset - PRE)
    env = envelope(y, int(0.02 * RATE))
    top = env.max()
    above = np.nonzero(env > top + TAIL_DB)[0]
    end = min(len(y), int(above[-1]) + 1 if len(above) else len(y), start + int(longest * RATE))
    z = y[start:end].copy()
    # fade in over the frames before the attack, so the cut can't click
    n_in = max(onset - start, FADE_IN)
    z[:n_in] *= (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n_in + 1)[:-1]))[:, None]
    n_out = min(int(fade * RATE), len(z) // 2)
    z[-n_out:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, n_out)))[:, None]
    return z, onset - start


# K-weighting (ITU-R BS.1770) at 48 kHz, for each hit's loudness
_K1 = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
                [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]])


def kweight(x):
    return sosfilt(_K1, x, axis=0)


def measures(z):
    k = kweight(z)
    w = int(0.4 * RATE)
    e = (k[:w] ** 2).sum(axis=1).mean() if len(k) >= w else (k ** 2).sum(axis=1).sum() / w
    a = np.abs(z).max(axis=1)
    return {
        'frames': len(z),
        'peak': round(20 * math.log10(a.max() + 1e-12), 2),
        'loud': round(10 * math.log10(e + 1e-20) - 0.691, 2),  # LUFS-like, the first 400 ms
        'first': round(20 * math.log10(np.abs(z[0]).max() + 1e-12), 1),
        'last': round(20 * math.log10(np.abs(z[-1]).max() + 1e-12), 1),
        'dc': round(float(np.abs(z.mean(axis=0)).max()), 7),
    }


def job(args):
    piece, li, lay, take, mics = args
    _, longest, fade = PIECES[piece]
    x, tune = mix_hit(piece, mics)
    y = to_rate(x, tune)
    z, attack = trim(y, longest, fade)
    return piece, li, lay, take, z, attack, tune


def main(out, only):
    os.makedirs(out, exist_ok=True)
    jobs = []
    for piece, ((key, label), _, _) in PIECES.items():
        if only and piece not in only:
            continue
        p = src.piece(key, label)
        for li, (lay, takes) in enumerate(p.items(), 1):
            for take, mics in sorted(takes.items()):
                jobs.append((piece, li, lay, take, mics))
    with Pool(24) as pool:
        res = pool.map(job, jobs, chunksize=1)
    # one gain for the whole kit, so the pieces keep the balance the source gives them: its loudest hit at -1 dBFS
    path = os.path.join(out, 'hits.json')
    old = json.load(open(path)) if os.path.exists(path) else {}
    gain_db = old.get('gain_db')
    if gain_db is None:
        top = max(np.abs(z).max() for *_, z, _, _ in [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in res])
        gain_db = round(-1.0 - 20 * math.log10(top), 2)
    g = 10 ** (gain_db / 20)
    hits = old.get('hits', {})
    for piece, li, lay, take, z, attack, tune in res:
        z = z * g
        if np.abs(z).max() >= 1.0:
            raise SystemExit(f'{piece} {li} {take} clips at the kit gain: rebuild every piece')
        d = os.path.join(out, 'samples', piece)
        os.makedirs(d, exist_ok=True)
        name = f'{piece}_v{li}_{take:02d}.flac'
        sf.write(os.path.join(d, name), z, RATE, subtype='PCM_16', format='FLAC')
        m = measures(z)
        m.update({'piece': piece, 'layer': li, 'vel': list(lay), 'take': take, 'attack': attack, 'tune': tune,
                  'file': f'samples/{piece}/{name}'})
        hits[f'{piece}/{name}'] = m
    json.dump({'gain_db': gain_db, 'mix': MIX, 'hits': dict(sorted(hits.items()))}, open(path, 'w'), indent=0)
    print(f'{len(res)} hits, kit gain {gain_db:+.2f} dB')


if __name__ == '__main__':
    main(sys.argv[1], set(sys.argv[2:]))
