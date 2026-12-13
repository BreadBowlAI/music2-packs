"""Measuring piano recordings: onset, noise, loudness (K-weighted, as BS.1770), brightness, decay,
and pitch from a fit of the string's overtones (a stiff string's overtones run sharp:
f_n = n f0 sqrt(1 + B n^2))."""
import math
import numpy as np
import soundfile as sf
from scipy.signal import lfilter

def db(x):
    return 20 * math.log10(max(float(x), 1e-12))

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def name(m):
    return f"{NAMES[m % 12]}{m // 12 - 1}"

def note_of(s):
    import re
    m = re.match(r'([A-G])(#?)(\d)', s)
    n = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m.group(1)] + (1 if m.group(2) else 0)
    return 12 * (int(m.group(3)) + 1) + n

def read(p):
    """A recording as float64 frames at 48 kHz. Accurate-Salamander retunes by the rate in a file's
    header (48139 Hz plays 5 cents sharp; its C3 is A2's recording at 56950 Hz, 3 semitones up):
    such a file is resampled to 48 kHz as a player would play it (polyphase, scipy)."""
    x, sr = sf.read(p, dtype='float64', always_2d=True)
    if sr != 48000:
        from fractions import Fraction
        from scipy.signal import resample_poly
        f = Fraction(48000, sr).limit_denominator(4000)
        x = resample_poly(x, f.numerator, f.denominator, axis=0)
        sr = 48000
    return x, sr

def env(m, sr, win_s):
    w = max(1, int(win_s * sr))
    c = np.concatenate([[0.0], np.cumsum(m * m)])
    e = (c[w:] - c[:-w]) / w
    out = np.zeros(len(m))
    out[w // 2: w // 2 + len(e)] = e
    return np.sqrt(np.maximum(out, 0))

def kweight(x, sr):
    """BS.1770 K-weighting (the two biquads), for 48 kHz (coefficients from the standard)."""
    assert sr == 48000
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    return lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)

def loudness(x, sr, a, b):
    """K-weighted mean square of frames a..b, summed over channels, in LUFS-like dB."""
    y = kweight(x[a:b], sr)
    ms = (y * y).mean(axis=0).sum()
    return -0.691 + 10 * math.log10(max(ms, 1e-20))

def onset(x, sr, rel_db=-40.0):
    """The first frame where the note starts: the first over rel_db under the peak, then back to
    where the 1 ms level was still under 4x the noise before it (or 60 dB under the peak)."""
    m = np.abs(x).max(axis=1)
    pk = m.max()
    first = int(np.argmax(m > pk * 10 ** (rel_db / 20)))
    mono = x.mean(axis=1)
    e = env(mono, sr, 0.001)
    pre = mono[:max(first - int(0.003 * sr), 1)]
    nz = float(np.sqrt(np.mean(pre ** 2))) if len(pre) > 48 else pk * 1e-4
    th = max(nz * 4, pk * 1e-3)
    i = first
    while i > 0 and e[i] > th:
        i -= 1
    return i, first, nz

def noise_floor(x, sr):
    e = env(x.mean(axis=1), sr, 0.05)
    v = e[::int(0.025 * sr)]
    v = v[v > 0]
    return float(np.percentile(v, 2)) if len(v) else 1e-9

def centroid(x, sr, a, n):
    seg = x[a:a + n].mean(axis=1)
    if len(seg) < 256:
        return 0.0
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    k = f > 20
    return float((X[k] * f[k]).sum() / max(X[k].sum(), 1e-20))

def spectrum_bands(x, sr, a, n, edges):
    seg = x[a:a + n].mean(axis=1)
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        k = (f >= lo) & (f < hi)
        out.append(10 * math.log10(max(X[k].sum(), 1e-30)))
    return out

def decay_times(x, sr, a):
    e = env(x.mean(axis=1), sr, 0.05)
    top = e[a:].max()
    ip = a + int(np.argmax(e[a:]))
    out = {}
    for d in (20, 40, 60):
        k = np.where(e[ip:] < top * 10 ** (-d / 20))[0]
        out[d] = (k[0] / sr) if len(k) else None
    return out

def _peak(X, nfft, sr, f, cents):
    lo = int(f * 2 ** (-cents / 1200) * nfft / sr)
    hi = int(f * 2 ** (cents / 1200) * nfft / sr) + 1
    if lo < 2 or hi >= len(X) - 1:
        return None
    k = lo + int(np.argmax(X[lo:hi]))
    if k <= lo or k >= hi - 1:
        return None   # at the window's edge: not a peak inside it
    a, b, c = np.log(X[k - 1] + 1e-30), np.log(X[k] + 1e-30), np.log(X[k + 1] + 1e-30)
    den = a - 2 * b + c
    p = 0.5 * (a - c) / den if den != 0 else 0
    # how far it stands over the spectrum around it (a half-semitone either side)
    blo, bhi = int(f * 0.94 * nfft / sr), int(f * 1.06 * nfft / sr) + 1
    around = np.median(X[blo:bhi])
    return (k + p) * sr / nfft, float(X[k]), 20 * math.log10(X[k] / max(around, 1e-30))

def pitch_window(midi, sr):
    """Where every pitch here is read: from 0.1 s after the onset (0.05 s from C6 up, which dies
    away sooner), for 1.0 s (1.2 s under A2, for the bass's close overtones)."""
    return int((0.1 if midi < 84 else 0.05) * sr), int((1.2 if midi < 45 else 1.0) * sr)

def pitch_fit(x, sr, midi, start, length=None, max_partials=None):
    """Fit f_n = n f0 sqrt(1 + B n^2) to the overtones of x[start:start+length] (mono).
    Returns dict(f1 = the first overtone's frequency, f0, B, used = [(n, Hz, level)]), or None."""
    f_nom = hz(midi)
    if length is None:
        length = int(min(2.0, max(0.35, 60 / f_nom)) * sr)
    seg = x[start:start + length].mean(axis=1)
    if len(seg) < 4096:
        return None
    nfft = 1 << int(math.ceil(math.log2(len(seg) * 8)))
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
    top_hz = min(sr * 0.45, 9000.0)
    if max_partials is None:
        max_partials = 16 if midi < 45 else (10 if midi < 70 else 6)
    # B grows up the keyboard: a rough start, refined as partials come in
    B = 10 ** (-4.3 + (midi - 21) / 87 * 2.6)
    f0 = f_nom
    found = {}
    for rnd in range(3):
        found = {}
        for n in range(1, max_partials + 1):
            fp = n * f0 * math.sqrt(1 + B * n * n)
            if fp > top_hz:
                break
            # the top notes may be far out of tune (Salamander's C8 is a semitone sharp): look wide first
            wide = 130 if midi >= 90 else 45
            r = _peak(X, nfft, sr, fp, wide if rnd == 0 else 20)
            if r and r[2] > 12:
                found[n] = r
        if len(found) >= 2:
            ns = np.array(sorted(found))
            fs = np.array([found[n][0] for n in ns])
            w = np.array([found[n][1] for n in ns])
            y = (fs / ns) ** 2
            A = np.vstack([np.ones_like(ns, dtype=float), ns.astype(float) ** 2]).T
            Wt = np.sqrt(w / w.max())
            sol, *_ = np.linalg.lstsq(A * Wt[:, None], y * Wt, rcond=None)
            a, b = sol
            if a > 0:
                f0 = math.sqrt(a)
                B = max(b / a, 0.0)
        elif len(found) == 1:
            n = list(found)[0]
            f0 = found[n][0] / n / math.sqrt(1 + B * n * n)
        else:
            return None
    f1 = f0 * math.sqrt(1 + B)
    return dict(f1=f1, f0=f0, B=B, used=[(n, found[n][0], found[n][1]) for n in sorted(found)])

def cents(f, ref):
    return 1200 * math.log2(f / ref)
