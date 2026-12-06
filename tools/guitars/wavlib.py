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

def harmonic_pitch(x, sr, expect_hz, start_s, seg_s, span=80, nh=16, tol=20, dominance=(250.0, 3000.0), low_weight=0.25):
    """The pitch a listener hears, in Hz, of a recording expected within `span` cents of expect_hz: every
    harmonic template from -span to +span cents (2-cent steps) is scored by the spectral peaks lying within
    `tol` cents of its harmonics (each peak's level, weighted 1 inside the ear's dominance region, 250 Hz to
    3 kHz, and low_weight outside it, so a fundamental pulled by the body's resonance doesn't decide); the best
    one is refined to the weighted median of its peaks / their harmonic number. Never an octave off."""
    m = mono(x)
    st = max(0, int(start_s * sr))
    seg = m[st: st + int(seg_s * sr)]
    if len(seg) < 2048:
        return None
    n = len(seg)
    nfft = 1 << int(math.ceil(math.log2(n * 4)))
    X = np.abs(np.fft.rfft(seg * np.hanning(n), nfft)) + 1e-30
    lx = np.log(X)
    fmax = min(sr / 2 * 0.9, expect_hz * 2 ** (span / 1200) * (nh + 0.5))
    kmax = int(fmax * nfft / sr)
    i = np.arange(1, kmax - 1)
    top = X[1:kmax].max()
    loc = i[(X[i] > X[i - 1]) & (X[i] >= X[i + 1]) & (X[i] > top * 10 ** (-45 / 20))]
    if not len(loc):
        return None
    a, b, c = lx[loc - 1], lx[loc], lx[loc + 1]
    den = a - 2 * b + c
    p = loc + np.where(den != 0, 0.5 * (a - c) / np.where(den != 0, den, 1), 0)
    pf = p * sr / nfft
    amp = X[loc] * np.where((pf >= dominance[0]) & (pf <= dominance[1]), 1.0, low_weight)
    best = None
    for cc in np.arange(-span, span + 1, 2):
        f = expect_hz * 2 ** (cc / 1200)
        h = np.round(pf / f)
        ok = (h >= 1) & (h <= nh) & (np.abs(1200 * np.log2(pf / np.maximum(h, 1) / f)) < tol)
        sc = float(amp[ok].sum())
        if best is None or sc > best[0]:
            best = (sc, f)
    if not best or best[0] <= 0:
        return None
    f = best[1]
    h = np.round(pf / f)
    ok = (h >= 1) & (h <= nh) & (np.abs(1200 * np.log2(pf / np.maximum(h, 1) / f)) < tol)
    v = pf[ok] / h[ok]
    w = amp[ok]
    o = np.argsort(v)
    v, w = v[o], w[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, cw[-1] / 2)])

def perceived_pitch(x, sr, expect_hz, start_s, end_s, span=80):
    """The pitch of a note as heard, in cents from expect_hz: harmonic_pitch() in short windows (8 periods, at
    least 120 ms, half overlapping) from start_s to end_s, their level-weighted median (the loud early part
    counts most), and how much it wanders (the weighted spread between the 20th and 80th percentiles, cents).
    (None, None) when nothing is measured."""
    m = mono(x)
    win = max(0.12, 8 / expect_hz)
    est = []
    t = start_s
    first = None
    while t + win <= end_s + 1e-9 and int((t + win) * sr) <= len(m):
        seg = m[int(t * sr): int((t + win) * sr)]
        lv = float(np.sqrt((seg ** 2).mean()))
        first = first or lv
        if first and lv < first * 10 ** (-30 / 20):
            break
        f = harmonic_pitch(seg, sr, expect_hz, 0, win, span=span)
        if f:
            est.append((cents(f, expect_hz), lv * lv))
        t += win / 2
    if not est:
        return None, None
    v = np.array([e[0] for e in est]); w = np.array([e[1] for e in est])
    o = np.argsort(v); v, w = v[o], w[o]
    cw = np.cumsum(w) / w.sum()
    med = float(v[np.searchsorted(cw, 0.5)])
    spread = float(v[min(len(v) - 1, np.searchsorted(cw, 0.8))] - v[np.searchsorted(cw, 0.2)])
    return med, spread

def note_pitch(x, sr, expect_hz, onset_s, length_s=0.7, skip_s=0.1, span=80):
    """The pitch of a note as heard, in cents from expect_hz: harmonic_pitch() over one long window from
    skip_s after its onset (past the pluck's own noise) for up to length_s, so the louder early part weighs most
    and the frequency resolution is fine; and how much it wanders: the largest difference between three
    windows a third as long (cents). (None, None) when nothing is measured."""
    m = mono(x)
    a = onset_s + skip_s
    L = min(length_s, len(m) / sr - a - 0.01)
    if L < 0.12:
        a = onset_s + 0.02
        L = min(length_s, len(m) / sr - a - 0.01)
    if L < 0.08:
        return None, None
    f = harmonic_pitch(m, sr, expect_hz, a, L, span=span)
    if not f:
        return None, None
    c = cents(f, expect_hz)
    parts = []
    for i in range(3):
        g = harmonic_pitch(m, sr, f, a + i * L / 3, L / 3, span=30)
        if g:
            parts.append(cents(g, expect_hz))
    spread = (max(parts) - min(parts)) if len(parts) > 1 else None
    return c, spread

def note_pitch2(x, sr, expect_hz, onset_s, length_s=0.7, skip_s=0.1, span=80):
    """The pitch of a note as heard, in cents from expect_hz, robust to a glide or a stray window:
    harmonic_pitch() in windows of max(0.2 s, 10 periods), half overlapping, from skip_s after the onset for
    length_s; the level-weighted median, then again without the windows more than 15 cents from it. Returns
    (cents, spread), the spread being the weighted 20th-80th percentile range of all windows (cents)."""
    m = mono(x)
    w = max(0.2, 10 / expect_hz)
    a = onset_s + skip_s
    end = min(len(m) / sr, onset_s + skip_s + length_s)
    if end - a < w:
        a = max(onset_s + 0.02, end - w)
    est = []
    t = a
    while t + w <= end + 1e-9 or not est:
        if int((t + w) * sr) > len(m):
            break
        seg = m[int(t * sr): int((t + w) * sr)]
        f = harmonic_pitch(seg, sr, expect_hz, 0, w, span=span)
        if f:
            est.append((cents(f, expect_hz), float((seg ** 2).mean())))
        t += w / 2
        if t + w > end + 1e-9:
            break
    if not est:
        return None, None
    def wmed(e, q=0.5):
        v = np.array([p[0] for p in e]); ww = np.array([p[1] for p in e]) + 1e-30
        o = np.argsort(v); v, ww = v[o], ww[o]
        cw = np.cumsum(ww) / ww.sum()
        return float(v[min(len(v) - 1, np.searchsorted(cw, q))])
    m0 = wmed(est)
    kept = [p for p in est if abs(p[0] - m0) <= 15] or est
    spread = wmed(est, 0.8) - wmed(est, 0.2)
    return wmed(kept), spread

def dominance(f):
    """How much a partial at f Hz counts for the pitch heard: most around 300 Hz to 1.5 kHz (the ear's
    dominance region for complex tones), smoothly less below and above."""
    return math.exp(-0.5 * (math.log2(max(f, 1.0) / 700.0) / 1.4) ** 2)

def partials_pitch(seg, sr, f, nh=12, tol=40):
    """The pitch (cents from f) of one window: each harmonic's peak within `tol` cents of h * f, its deviation
    weighted by its level times dominance(), averaged. A pulled fundamental counts a little, the harmonics the
    ear listens to most count most, and nothing flips between clusters. None when no harmonic is found."""
    n = len(seg)
    if n < 1024:
        return None
    nfft = 1 << int(math.ceil(math.log2(n * 4)))
    X = np.abs(np.fft.rfft((seg - seg.mean()) * np.hanning(n), nfft)) + 1e-30
    top = X.max()
    num = den = 0.0
    for h in range(1, nh + 1):
        fh = f * h
        if fh > sr / 2 * 0.9:
            break
        lo = int(fh * 2 ** (-tol / 1200) * nfft / sr)
        hi = int(fh * 2 ** (tol / 1200) * nfft / sr) + 1
        if lo < 1 or hi >= len(X) - 1:
            continue
        k = lo + int(np.argmax(X[lo:hi]))
        if X[k] < top * 10 ** (-50 / 20) or k <= lo or k >= hi - 1:
            continue
        a, b, c = math.log(X[k - 1]), math.log(X[k]), math.log(X[k + 1])
        d = a - 2 * b + c
        p = k + (0.5 * (a - c) / d if d != 0 else 0)
        dev = 1200 * math.log2(p * sr / nfft / fh)
        w = X[k] * dominance(fh)
        num += w * dev
        den += w
    return num / den if den > 0 else None

def note_pitch3(x, sr, expect_hz, onset_s, length_s=0.7, skip_s=0.1, span=80):
    """The pitch of a note as heard, in cents from expect_hz: partials_pitch() in windows of max(0.15 s,
    8 periods), half overlapping, from skip_s after the onset for length_s, each window's estimate centred on
    the last one's (a glide is followed), their level-weighted mean, windows more than 25 cents from it left out
    and the mean taken again. The first window's centre comes from harmonic_pitch() within `span` cents.
    Returns (cents, spread): spread is the largest minus the smallest window (cents)."""
    m = mono(x)
    w = max(0.15, 8 / expect_hz)
    a = onset_s + skip_s
    end = min(len(m) / sr, onset_s + skip_s + length_s)
    if end - a < w:
        a = max(onset_s + 0.02, end - w)
    first = m[int(a * sr): int((a + w) * sr)]
    # where to start: YIN's period over the first window (within 1.5 semitones), else the best harmonic template
    f = None
    if len(first) >= 2048:
        y = yin(m[int(a * sr): int((a + w) * sr) + int(sr / expect_hz * 1.2)], sr, fmin=expect_hz * 2 ** (-1.5 / 12),
                fmax=expect_hz * 2 ** (1.5 / 12))
        if y and abs(cents(y, expect_hz)) <= span:
            f = y
        else:
            f = harmonic_pitch(first, sr, expect_hz, 0, len(first) / sr, span=span)
    if not f:
        return None, None
    est = []
    t = a
    while int((t + w) * sr) <= len(m) and t + w <= end + 1e-9:
        seg = m[int(t * sr): int((t + w) * sr)]
        c = partials_pitch(seg, sr, f)
        if c is not None:
            f = f * 2 ** (c / 1200)
            est.append((cents(f, expect_hz), float((seg ** 2).mean())))
        t += w / 2
    if not est:
        return cents(f, expect_hz), None
    v = np.array([e[0] for e in est]); ww = np.array([e[1] for e in est]) + 1e-30
    mean = float(np.average(v, weights=ww))
    keep = np.abs(v - mean) <= 25
    if keep.any():
        mean = float(np.average(v[keep], weights=ww[keep]))
    return mean, float(v.max() - v.min())

def yin_pitch(m, sr, expect_hz, a, end):
    """YIN's period in windows of max(0.1 s, 6 periods), half overlapping, from a to end (s): the level-weighted
    mean in cents from expect_hz, the windows more than 20 cents from it left out. None when nothing is found."""
    w = max(0.1, 6 / expect_hz)
    est = []
    t = a
    while t + w <= end + 1e-9 and int((t + w) * sr) + int(sr / expect_hz * 1.2) <= len(m):
        seg = m[int(t * sr): int((t + w) * sr) + int(sr / expect_hz * 1.2)]
        y = yin(seg, sr, fmin=expect_hz * 2 ** (-1.5 / 12), fmax=expect_hz * 2 ** (1.5 / 12))
        if y:
            est.append((cents(y, expect_hz), float((seg ** 2).mean())))
        t += w / 2
    if not est:
        return None
    v = np.array([e[0] for e in est]); ww = np.array([e[1] for e in est]) + 1e-30
    mean = float(np.average(v, weights=ww))
    keep = np.abs(v - mean) <= 20
    return float(np.average(v[keep], weights=ww[keep])) if keep.any() else mean

def note_pitch4(x, sr, expect_hz, onset_s, length_s=0.7, skip_s=0.1, span=80):
    """The pitch of a note as heard, in cents from expect_hz. A centre first: YIN's level-weighted period over the
    window (or the best harmonic template when YIN finds none); then partials_pitch() around that same centre in
    windows of max(0.15 s, 8 periods), half overlapping, from skip_s after the onset for length_s, level-weighted:
    the harmonics the ear listens to count most, a fundamental pulled by the body counts little, and a shift of the
    whole note moves the answer by exactly as much. Returns (cents, spread of the windows)."""
    m = mono(x)
    w = max(0.15, 8 / expect_hz)
    a = onset_s + skip_s
    end = min(len(m) / sr, onset_s + skip_s + length_s)
    if end - a < w:
        a = max(onset_s + 0.02, end - w)
    c0 = yin_pitch(m, sr, expect_hz, a, end)
    if c0 is None or abs(c0) > span:
        f = harmonic_pitch(m, sr, expect_hz, a, end - a, span=span)
        if not f:
            return None, None
    else:
        f = expect_hz * 2 ** (c0 / 1200)
    est = []
    t = a
    while int((t + w) * sr) <= len(m) and t + w <= end + 1e-9:
        seg = m[int(t * sr): int((t + w) * sr)]
        c = partials_pitch(seg, sr, f, tol=50)
        if c is not None:
            est.append((cents(f, expect_hz) + c, float((seg ** 2).mean())))
        t += w / 2
    if not est:
        return cents(f, expect_hz), None
    v = np.array([e[0] for e in est]); ww = np.array([e[1] for e in est]) + 1e-30
    mean = float(np.average(v, weights=ww))
    keep = np.abs(v - mean) <= 25
    if keep.any():
        mean = float(np.average(v[keep], weights=ww[keep]))
    return mean, float(v.max() - v.min())
