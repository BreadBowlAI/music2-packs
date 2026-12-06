"""Small WAV helpers for making the recorded packs: RIFF chunks, smpl loops, pitch."""
import struct, re, math
import numpy as np
import soundfile as sf

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

def chunks(path):
    out = {}
    with open(path, 'rb') as f:
        head = f.read(12)
        if head[:4] != b'RIFF' or head[8:12] != b'WAVE':
            return out
        while True:
            h = f.read(8)
            if len(h) < 8:
                break
            cid, size = h[:4], struct.unpack('<I', h[4:])[0]
            if cid == b'data':
                out[cid] = (f.tell(), size)
                f.seek(size + (size & 1), 1)
            else:
                out[cid] = f.read(size)
                if size & 1:
                    f.read(1)
    return out

def smpl_loops(path):
    c = chunks(path).get(b'smpl')
    if not c or len(c) < 36:
        return None, []
    unity = struct.unpack('<I', c[12:16])[0]
    frac = struct.unpack('<I', c[16:20])[0]
    n = struct.unpack('<I', c[28:32])[0]
    loops = []
    for i in range(n):
        o = 36 + 24 * i
        if o + 24 > len(c):
            break
        _, typ, start, end, _, _ = struct.unpack('<IIIIII', c[o:o + 24])
        loops.append((typ, start, end))
    return unity, loops

def note_number(name, c4=60):
    """'C#4', 'Db4', 'A-1' -> MIDI number with C4 = c4."""
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d+)', name)
    if not m:
        return None
    n = NOTE[m.group(1).upper()] + {'#': 1, 'b': -1, '': 0}[m.group(2)]
    return c4 + n + 12 * (int(m.group(3)) - 4)

def mono(x):
    return x.mean(axis=1) if x.ndim > 1 else x

def yin(x, sr, fmin=25.0, fmax=4200.0):
    """Rough f0 of a steady piece (YIN's difference function), or None."""
    tmax = int(sr / fmin)
    tmin = max(2, int(sr / fmax))
    n = len(x) - tmax
    if n < 512:
        return None
    w = min(n, 4096)
    x = x - x.mean()
    d = np.zeros(tmax + 1)
    ref = x[:w]
    # difference function via FFT
    for t in range(1, tmax + 1):
        seg = x[t:t + w]
        d[t] = np.sum((ref - seg) ** 2)
    cm = np.ones_like(d)
    cs = np.cumsum(d[1:])
    cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(cs, 1e-20)
    cand = np.where(cm[tmin:] < 0.15)[0]
    if len(cand):
        t = cand[0] + tmin
        while t + 1 <= tmax and cm[t + 1] < cm[t]:
            t += 1
    else:
        t = int(np.argmin(cm[tmin:]) + tmin)
        if cm[t] > 0.4:
            return None
    if 1 <= t < tmax:
        a, b, c = cm[t - 1], cm[t], cm[t + 1]
        den = a - 2 * b + c
        t = t + (0.5 * (a - c) / den if den != 0 else 0)
    return sr / t

def peak_near(x, sr, f, cents=80):
    """The spectrum's strongest peak within `cents` of f (Hann, zero-padded, parabolic): its Hz and level."""
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(n * 4)))
    X = np.abs(np.fft.rfft(x * np.hanning(n), nfft))
    lo = int(f * 2 ** (-cents / 1200) * nfft / sr)
    hi = int(f * 2 ** (cents / 1200) * nfft / sr) + 1
    if hi >= len(X) - 1 or lo < 1:
        return None, 0
    k = lo + int(np.argmax(X[lo:hi]))
    if k <= 0 or k >= len(X) - 1:
        return None, 0
    a, b, c = np.log(X[k - 1] + 1e-30), np.log(X[k] + 1e-30), np.log(X[k + 1] + 1e-30)
    den = a - 2 * b + c
    p = 0.5 * (a - c) / den if den != 0 else 0
    return (k + p) * sr / nfft, X[k]

def measure_pitch(x, sr, expect_hz, start=None, length=None, harmonics=(1, 2, 3, 4)):
    """Measured fundamental in Hz near expect_hz (any octave is NOT searched: give the right one).
    Uses the harmonics' peaks, each divided by its number, weighted by level."""
    x = mono(x)
    if start is None:
        # skip the attack: start where the level has fallen 1 dB from its peak, at least 60 ms in
        env = np.abs(x)
        pk = int(np.argmax(env))
        start = max(pk + int(0.06 * sr), int(0.08 * sr))
    if length is None:
        length = int(min(1.0, max(0.25, 40 / expect_hz)) * sr)
    seg = x[start:start + length]
    if len(seg) < 2048:
        seg = x[max(0, len(x) - 2048):]
    est = []
    for h in harmonics:
        if expect_hz * h > sr / 2 * 0.9:
            break
        f, lv = peak_near(seg, sr, expect_hz * h, 60 if h == 1 else 40)
        if f:
            est.append((f / h, lv))
    if not est:
        return None
    # trust the fundamental when it is strong, else the level-weighted mean
    tot = sum(l for _, l in est)
    return sum(f * l for f, l in est) / tot

def cents(f, ref):
    return 1200 * math.log2(f / ref)

def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

def prominence(seg, sr, f, cents=40):
    """How far (dB) the spectrum's peak within `cents` of f stands over the spectrum around it."""
    n = len(seg)
    nfft = 1 << int(math.ceil(math.log2(n * 2)))
    X = np.abs(np.fft.rfft(seg * np.hanning(n), nfft)) + 1e-20
    k = lambda hz_: int(hz_ * nfft / sr)
    lo, hi = k(f * 2 ** (-cents / 1200)), k(f * 2 ** (cents / 1200)) + 1
    if hi >= len(X) or lo < 1:
        return -99
    p = X[lo:hi].max()
    blo, bhi = k(f * 0.82), k(f * 1.22) + 1
    around = np.concatenate([X[blo:lo], X[hi:bhi]])
    if not len(around):
        return -99
    return 20 * math.log10(p / np.median(around))

def octave_of(x, sr, note, min_prom=14.0):
    """Which octave (-24..24 semitones from `note`) the recording's fundamental is in: the lowest
    candidate whose fundamental stands out of the spectrum."""
    m = mono(x)
    pk = int(np.argmax(np.abs(m)))
    st = pk + int(0.08 * sr)
    seg = m[st: st + int(0.6 * sr)]
    if len(seg) < int(0.2 * sr):
        seg = m[pk: pk + int(0.6 * sr)]
    if len(seg) < 4096:
        return None
    best = None
    for k in (-24, -12, 0, 12, 24):
        f = hz(note + k)
        if f < 20 or f > sr / 2 * 0.8:
            continue
        if prominence(seg, sr, f) >= min_prom:
            return k
    return None

def measure_pitch(x, sr, expect_hz, harmonics=None, seg_s=None, start_s=None, tol=35):
    """Measured fundamental (Hz) of a recording expected near expect_hz: every strong spectral peak
    that sits within 35 cents of a whole multiple of it (up to the 16th) gives peak / multiple; the
    level-weighted median of those. A missing or weak fundamental doesn't matter."""
    m = mono(x)
    a = np.abs(m)
    # from the note's start (where it first reaches a tenth of its peak), not from its peak: a held
    # note may be loudest anywhere
    pk = int(np.argmax(a > 0.1 * a.max()))
    if start_s is not None:
        st = int(start_s * sr) if start_s >= 0 else pk + int(-start_s * sr)
    else:
        st = pk + int(max(0.08, min(0.3, 8 / expect_hz)) * sr)
    L = int((seg_s or max(0.5, min(1.5, 60 / expect_hz))) * sr)
    seg = m[st: st + L]
    if len(seg) < int(0.15 * sr):
        seg = m[pk: pk + L]
    if len(seg) < 2048:
        return None
    n = len(seg)
    nfft = 1 << int(math.ceil(math.log2(n * 4)))
    X = np.abs(np.fft.rfft(seg * np.hanning(n), nfft)) + 1e-30
    lx = np.log(X)
    top = X.max()
    fmax = min(sr / 2 * 0.9, max(5000, expect_hz * 6))
    kmax = int(fmax * nfft / sr)
    i = np.arange(1, kmax - 1)
    loc = i[(X[i] > X[i - 1]) & (X[i] >= X[i + 1]) & (X[i] > top * 10 ** (-35 / 20))]
    hs = harmonics or range(1, 17)
    ests = []
    for k in loc:
        a, b, c = lx[k - 1], lx[k], lx[k + 1]
        den = a - 2 * b + c
        p = k + (0.5 * (a - c) / den if den != 0 else 0)
        f = p * sr / nfft
        h = round(f / expect_hz)
        if h < 1 or h not in hs:
            continue
        if abs(1200 * math.log2(f / (h * expect_hz))) > tol:
            continue
        ests.append((f / h, X[k]))
    if not ests:
        return None
    ests.sort()
    w = np.array([e[1] for e in ests]); v = np.array([e[0] for e in ests])
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, c[-1] / 2)])
