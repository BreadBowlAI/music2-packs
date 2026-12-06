"""How far each recording of a packed instrument sounds from its note, its region's `tune` applied: over the whole
note for a short one (above -20 dB), over its steady part for a held one (0.4 to 1.6 s after the attack, or its
loop). Prints the ones more than `limit` cents off.

    python -I tunecheck.py <pack> <id> [limit] [--fix]

--fix rewrites the `tune` of each region more than 3 cents off, so it sounds its note (the recording is untouched).
"""
import math
import os
import re
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402

PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'


def inst_freq(seg, sr, f0):
    """The fundamental's mean frequency over seg: band-pass 1.5 semitones around f0, then the Hilbert phase's
    slope, weighted by its amplitude (robust to vibrato, which the spectrum's peak isn't)."""
    from scipy.signal import butter, sosfiltfilt, hilbert
    lo, hi = f0 * 2 ** (-1.5 / 12), f0 * 2 ** (1.5 / 12)
    y = sosfiltfilt(butter(4, [lo, hi], btype='band', fs=sr, output='sos'), seg)
    a = hilbert(y)
    ph = np.unwrap(np.angle(a))
    f = np.diff(ph) * sr / (2 * math.pi)
    w = np.abs(a[1:])
    k = int(0.01 * sr)  # leave out the filter's edges
    f, w = f[k:-k], w[k:-k]
    return float((f * w).sum() / w.sum()) if len(f) else None


def autocorr_median(seg, sr, f0):
    """The median of a pitch track (30 ms frames, 5 ms apart) by autocorrelation near f0."""
    T, w, out = sr / f0, int(0.03 * sr), []
    for s in range(0, len(seg) - w, int(0.005 * sr)):
        x = seg[s:s + w] - seg[s:s + w].mean()
        ac = np.correlate(x, x, 'full')[w - 1:]
        lo, hi = int(T * 0.94), int(T * 1.06) + 1
        if hi + 1 >= len(ac):
            break
        k = lo + int(np.argmax(ac[lo:hi]))
        y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
        d = y0 - 2 * y1 + y2
        out.append(sr / (k + (0.5 * (y0 - y2) / d if d else 0)))
    return float(np.median(out)) if out else None


def check(pack, iid, limit=5.0, fix=False):
    d = os.path.join(PACKS, pack)
    t = open(os.path.join(d, 'instruments', iid + '.toml')).read()
    out = []
    head, *blocks = t.split('[[region]]')
    new_blocks = []
    for b in blocks:
        new_blocks.append(b)
        if re.search(r'^trigger = "release"', b, re.M):
            continue
        f = re.search(r'^file = "(.*)"$', b, re.M).group(1)
        root = int(re.search(r'^root = (\d+)', b, re.M).group(1))
        tune = re.search(r'^tune = (-?\d+)', b, re.M)
        tune = int(tune.group(1)) if tune else 0
        loop = re.search(r'^loop = \[(\d+), (\d+)\]', b, re.M)
        x, sr = sf.read(os.path.join(d, f), always_2d=True)
        m = x.mean(axis=1)
        pk = np.abs(m).max()
        above = np.where(np.abs(m) > pk * 0.1)[0]
        o, end = int(above[0]), int(above[-1])
        if loop:
            a, z = int(loop.group(1)), int(loop.group(2))
        elif (end - o) / sr < 1.0:
            # a short note: its body, past the attack's first 60 ms (a sax scoops up into a note)
            a, z = (o + int(0.06 * sr) if (end - o) / sr > 0.15 else o), end
        else:
            a, z = o + int(0.4 * sr), min(end, o + int(1.6 * sr))
        # three measures; trusted only when they agree within 4 cents
        ests = [B.peak_near(m[a:z], sr, B.hz(root), 80), autocorr_median(m[a:z], sr, B.hz(root)), inst_freq(m[a:z], sr, B.hz(root))]
        cs3 = [1200 * math.log2(e / B.hz(root)) + tune for e in ests if e and e > 0]
        agree = len(cs3) == 3 and max(cs3) - min(cs3) <= 4.0
        c = float(np.mean(cs3)) if agree else None
        out.append((f, root, tune, c, [round(v, 1) for v in cs3]))
        if fix and c is not None and abs(c) > 3:
            nt = int(round(tune - c))
            if re.search(r'^tune = -?\d+$', b, re.M):
                nb = re.sub(r'^tune = -?\d+$', f'tune = {nt}', b, count=1, flags=re.M) if nt else re.sub(r'^tune = -?\d+\n', '', b, count=1, flags=re.M)
            else:
                nb = re.sub(r'^(keys = \[\d+, \d+\])$', lambda mm: mm.group(1) + (f'\ntune = {nt}' if nt else ''), b, count=1, flags=re.M)
                if re.search(r'^velocity = ', b, re.M):
                    nb = re.sub(r'^(velocity = \[\d+, \d+\])$', lambda mm: mm.group(1) + (f'\ntune = {nt}' if nt else ''), b, count=1, flags=re.M)
            new_blocks[-1] = nb
            print(f"   fixed {os.path.basename(f)}: tune {tune:+d} -> {nt:+d}")
    if fix:
        open(os.path.join(d, 'instruments', iid + '.toml'), 'w').write('[[region]]'.join([head] + new_blocks))
    bad = [r for r in out if r[3] is not None and abs(r[3]) > limit]
    unsure = [r for r in out if r[3] is None]
    cs = [r[3] for r in out if r[3] is not None]
    print(f"{pack}/{iid}: {len(out)} regions, median {np.median(cs):+.1f} cents; {len(bad)} more than {limit:g} off; "
          f"{len(unsure)} where the measures disagree (left as they are)"
          + ''.join(f"\n   {os.path.basename(f):45s} {B.mname(r):4s} tune {tn:+4d} -> sounds {c:+.1f} ({e})" for f, r, tn, c, e in bad)
          + ''.join(f"\n   ? {os.path.basename(f):43s} {B.mname(r):4s} tune {tn:+4d}: {e}" for f, r, tn, c, e in unsure))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--fix']
    check(args[0], args[1], float(args[2]) if len(args) > 2 else 5.0, '--fix' in sys.argv)
