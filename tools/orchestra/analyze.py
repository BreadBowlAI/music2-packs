"""Measuring and preparing recordings: pitch, onset, ends, loops, loudness, 16-bit writing."""
import math
import numpy as np
import soundfile as sf
from scipy import signal

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def midi_name(m):
    return f"{NOTE_NAMES[m % 12]}{m // 12 - 1}"


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def load(path):
    x, sr = sf.read(path, dtype="float64", always_2d=True)
    return x, sr


def env_frames(x, sr, hop=0.01, win=0.03):
    """RMS envelope (max over channels) in frames of `hop` seconds."""
    h = max(1, int(hop * sr))
    w = max(h, int(win * sr))
    p = (x ** 2).max(axis=1)
    c = np.concatenate([[0.0], np.cumsum(p)])
    idx = np.arange(0, max(1, len(p) - w + 1), h)
    e = np.sqrt((c[idx + w] - c[idx]) / w)
    return e, h


def onset(x, sr, rel_db=-40.0, back_ms=3.0):
    """First frame where the sound rises out of its leading silence, backed off a little so the attack stays whole."""
    a = np.abs(x).max(axis=1)
    peak = a.max()
    if peak <= 0:
        return 0
    # noise floor from the very start (first 2 ms) when the file starts in near-silence
    thr = peak * 10 ** (rel_db / 20)
    i = int(np.argmax(a > thr))
    # walk back to where the envelope is down at the noise or 20 dB under the threshold
    lo = peak * 10 ** ((rel_db - 20) / 20)
    j = i
    limit = max(0, i - int(0.02 * sr))
    while j > limit and a[j] > lo:
        j -= 1
    j = max(0, j - int(back_ms / 1000 * sr))
    return j


def tail_end(x, sr, rel_db=-60.0, min_len=0.05):
    """Last sample where the 30 ms RMS is above `rel_db` from the loudest, or above the noise floor plus 6 dB."""
    e, h = env_frames(x, sr)
    if len(e) == 0:
        return len(x)
    peak = e.max()
    floor = np.percentile(e[-max(5, len(e) // 20):], 50) if len(e) > 20 else 0.0
    thr = max(peak * 10 ** (rel_db / 20), floor * 2.0)
    above = np.nonzero(e > thr)[0]
    last = above[-1] if len(above) else 0
    end = min(len(x), (last + 1) * h + int(0.03 * sr))
    return max(end, int(min_len * sr))


def raised_cos_fade(n):
    t = np.linspace(0, 1, n, endpoint=False) + 0.5 / n
    return 0.5 * (1 + np.cos(np.pi * t))  # 1 -> 0


def spectrum(x, sr, a, b, nfft=1 << 18):
    seg = x[a:b].mean(axis=1)
    seg = seg - seg.mean()
    w = np.hanning(len(seg))
    n = max(nfft, 1 << int(math.ceil(math.log2(len(seg) * 2))))
    mag = np.abs(np.fft.rfft(seg * w, n))
    return mag, sr / n


def peak_near(mag, df, f, cents=40):
    lo = max(1, int(f * 2 ** (-cents / 1200) / df))
    hi = min(len(mag) - 2, int(math.ceil(f * 2 ** (cents / 1200) / df)))
    if hi <= lo:
        return None, 0.0
    k = lo + int(np.argmax(mag[lo:hi + 1]))
    if k <= 0 or k >= len(mag) - 1:
        return k * df, mag[k]
    y0, y1, y2 = np.log(mag[k - 1] + 1e-20), np.log(mag[k] + 1e-20), np.log(mag[k + 1] + 1e-20)
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) if (y0 - 2 * y1 + y2) != 0 else 0.0
    return (k + d) * df, mag[k]


def harmonic_pitch(mag, df, f_guess, nh=10, cents=40):
    """Refine a fundamental from the peaks near its harmonics; returns (f0, harmonic sum, odd-harmonic sum)."""
    fs, ws, total, odd = [], [], 0.0, 0.0
    f0 = f_guess
    # first pass on the fundamental and the 2nd, then the rest around the refined f0
    for h in range(1, nh + 1):
        f, m = peak_near(mag, df, f0 * h, cents)
        if f is None:
            continue
        fs.append(f / h)
        ws.append(m)
        total += m
        if h % 2 == 1:
            odd += m
        if h == 2 and len(ws) >= 2:
            f0 = np.average(fs, weights=ws)
    if not ws:
        return f_guess, 0.0, 0.0
    fs, ws = np.array(fs), np.array(ws)
    # weighted median of the per-harmonic estimates
    o = np.argsort(fs)
    cw = np.cumsum(ws[o])
    f0 = fs[o][np.searchsorted(cw, cw[-1] / 2)]
    return f0, total, odd


def scan_pitch(mag, df, f_exp, span=1.5, nh=8):
    """The fundamental within `span` semitones of f_exp whose harmonics hold the most (5-cent steps), refined on
    its harmonics' peaks. Finds a recording named a semitone off its real note."""
    best = None
    for c in np.arange(-span * 100, span * 100 + 1, 5):
        f = f_exp * 2 ** (c / 1200)
        sc = 0.0
        for h in range(1, nh + 1):
            if h * f >= (len(mag) - 2) * df:
                break
            lo, hi = int(h * f * 2 ** (-12 / 1200) / df), int(h * f * 2 ** (12 / 1200) / df) + 1
            sc += mag[lo:hi + 1].max() / h ** 0.5
        if best is None or sc > best[0]:
            best = (sc, f)
    f0, _, _ = harmonic_pitch(mag, df, best[1], nh=nh, cents=20)
    return f0


def measure_pitch(x, sr, a, b, midi_guess, octaves=(-1, 0, 1), mode="harmonic"):
    """Measure a recording's pitch near `midi_guess`'s pitch class.

    harmonic: a fundamental and its harmonics (strings, winds, brass). Each octave is scored by its harmonics'
      peaks; an octave too low is caught because its odd harmonics hold nothing.
    peak: the strongest single peak near the guess's pitch class (bars: marimba, xylophone, glockenspiel).
    Returns (midi as a float, details).
    """
    mag, df = spectrum(x, sr, a, b)
    res = []
    for o in octaves:
        g = hz(midi_guess + 12 * o)
        if g < 20 or g > sr / 2.5:
            continue
        if mode == "peak":
            f, m = peak_near(mag, df, g, 60)
            res.append((o, f, m, m, m))
        else:
            f0, tot, odd = harmonic_pitch(mag, df, g)
            # mean magnitude of the odd harmonics vs the spectrum around them
            res.append((o, f0, tot, odd, tot))
    if mode == "peak":
        best = max(res, key=lambda r: r[2])
    else:
        # prefer the highest octave whose fundamental-series explains the sound: an octave down is accepted only
        # when its odd harmonics are a real part of it (more than 30% of what the octave above them holds)
        res.sort(key=lambda r: r[0])
        best = None
        for i, r in enumerate(res):
            up = [q for q in res if q[0] == r[0] + 1]
            if up and r[3] < 0.3 * up[0][2]:
                continue  # its odd harmonics are empty: the real fundamental is higher
            best = r
            break
        if best is None:
            best = res[-1]
    f = best[1]
    if mode == "harmonic":
        per = {r[0]: 69 + 12 * math.log2(scan_pitch(mag, df, hz(midi_guess + 12 * r[0])) / 440.0) for r in res}
    else:
        per = {}
        for r in res:
            fo, _ = peak_near(mag, df, hz(midi_guess + 12 * r[0]), 150)
            per[r[0]] = 69 + 12 * math.log2(fo / 440.0)
    return 69 + 12 * math.log2(f / 440.0), {"octave": best[0], "hz": f, "per_oct": per,
                                            "scores": [(r[0], round(r[2], 2), round(r[3], 2)) for r in res]}


# --- loudness (ITU-R BS.1770 K-weighting) -------------------------------------------------------------

def k_filter(sr):
    # high shelf
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / sr)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    # high pass
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / sr)
    b2 = [1, -2, 1]
    a2 = [1, 2 * (K * K - 1) / (1 + K / Q + K * K), (1 - K / Q + K * K) / (1 + K / Q + K * K)]
    return (b1, a1), (b2, a2)


def momentary(x, sr, window=0.4):
    """Momentary loudness (400 ms windows, 100 ms hop), in LUFS, per window."""
    (b1, a1), (b2, a2) = k_filter(sr)
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    p = (y ** 2).sum(axis=1)
    w, h = int(window * sr), int(0.05 * sr)
    if len(p) < w:
        p = np.concatenate([p, np.zeros(w - len(p))])
    c = np.concatenate([[0.0], np.cumsum(p)])
    idx = np.arange(0, len(p) - w + 1, h)
    ms = (c[idx + w] - c[idx]) / w
    return -0.691 + 10 * np.log10(ms + 1e-20)


def loudness_of(x, sr, kind):
    """One number for how loud a note is: the median momentary loudness of its held part (sustained), or its
    loudest momentary loudness (short and struck notes)."""
    # a short note is heard over about 200 ms (the ear's own integration), so 400 ms windows would call it softer
    # than it sounds
    m = momentary(x, sr, 0.4 if kind == "sustain" else 0.2)
    if kind == "sustain":
        top = m.max()
        held = m[m > top - 6]
        return float(np.median(held))
    return float(m.max())


# --- loops -------------------------------------------------------------------------------------------

def steady_span(x, sr, start):
    """The held part of a sustained note: from its attack's end to where it starts to die, in samples."""
    e, h = env_frames(x[start:], sr, hop=0.02, win=0.1)
    if len(e) == 0:
        return None
    top = e.max()
    held = e[e > top * 10 ** (-12 / 20)]
    level = np.median(held)
    ok = e >= level * 10 ** (-4 / 20)
    idx = np.nonzero(ok)[0]
    if len(idx) == 0:
        return None
    a = idx[0]
    a = max(a, int(0.25 * sr / h))
    b = idx[-1]
    return start + a * h, start + b * h, level


def ncc_search(x, template_end, length, lo, hi):
    """Where, between lo and hi (positions of a window's END), does x look most like the `length` samples
    ending at template_end? Normalised cross-correlation summed over channels."""
    T = x[template_end - length:template_end]
    seg = x[lo - length:hi]
    num = np.zeros(hi - lo + 1)
    for c in range(x.shape[1]):
        num += signal.fftconvolve(seg[:, c], T[::-1, c], mode="valid")[: hi - lo + 1]
    e = (seg ** 2).sum(axis=1)
    ce = np.concatenate([[0.0], np.cumsum(e)])
    win = ce[length:length + hi - lo + 1] - ce[0:hi - lo + 1]
    tn = math.sqrt((T ** 2).sum())
    return num / (np.sqrt(win) * tn + 1e-20)


def find_loop(x, sr, start, min_len=1.0, max_len=3.0, xfade=0.12, window=None):
    """Find a loop in the held part: returns (s, e, score, level_diff_db) with x[s:e] the loop (e exclusive):
    after x[e-1] comes x[s]. The windows of `xfade` seconds before s and before e must match in shape and
    level, so the crossfade baked into the file joins two near-equal sounds."""
    span = steady_span(x, sr, start)
    if span is None:
        return None
    a, b, level = span
    X = int(xfade * sr)
    Lmin, Lmax = int(min_len * sr), int(max_len * sr)
    b = b - int(0.1 * sr)
    if window is not None:
        b = min(b, a + X + int(window * sr))
    if b - a < Lmin + X:
        # too short for the asked length: take what there is, down to 0.4 s
        Lmin = int(0.4 * sr)
        if b - a < Lmin + X:
            return None
    best = None
    step = int(0.025 * sr)
    e_lo = a + X + Lmin
    # 25 ms levels, so a loop's ends avoid accents (a bow change, a breath): both ends near the held level
    fh = int(0.025 * sr)
    pw = (x ** 2).sum(axis=1)
    nfr = len(pw) // fh
    fl = 10 * np.log10(pw[:nfr * fh].reshape(nfr, fh).mean(axis=1) + 1e-20)
    held = float(np.median(fl[a // fh:b // fh])) if b // fh > a // fh else 0.0

    def dev(p0, p1):
        f0, f1 = max(0, p0 // fh), min(nfr, p1 // fh + 1)
        return float(np.abs(fl[f0:f1] - held).max()) if f1 > f0 else 0.0
    for e in range(b, e_lo - 1, -step):
        lo = max(a + X, e - Lmax)
        hi = e - Lmin
        if hi <= lo:
            continue
        c = ncc_search(x, e, X, lo, hi)
        k = int(np.argmax(c))
        s = lo + k
        # level match over 200 ms windows before each
        w = int(0.2 * sr)
        ls = math.sqrt((x[s - w:s] ** 2).mean() + 1e-20)
        le = math.sqrt((x[e - w:e] ** 2).mean() + 1e-20)
        ld = abs(20 * math.log10(ls / le))
        # the seam itself: the 5 ms after e (what would come next) against the 5 ms at s
        dv = dev(s - X, s + fh) + dev(e - X, e)
        score = c[k] - 0.1 * ld - 0.03 * dv + 0.02 * ((e - s) / sr)
        if best is None or score > best[2]:
            best = (s, e, score, ld, c[k])
    return best


def build_loop_file(x, sr, s0, s, e, xfade, tail):
    """The prepared file for a looped note: x from s0 to e, its last `xfade` seconds crossfaded into what comes
    before s (so the end leads into s), then `tail` seconds of what follows s, faded out. Returns
    (y, loop_start, loop_end) with the loop's both frames played, as PKG-15's `loop` says."""
    X = int(xfade * sr)
    A = x[e - X:e]
    B = x[s - X:s]
    rho = float((A * B).sum() / math.sqrt((A ** 2).sum() * (B ** 2).sum() + 1e-20))
    t = (np.arange(X) + 0.5) / X
    g_in = 0.5 - 0.5 * np.cos(np.pi * t)  # 0 -> 1
    g_out = 1 - g_in
    norm = np.sqrt(g_in ** 2 + g_out ** 2 + 2 * max(0.0, rho) * g_in * g_out)
    blend = (A * (g_out / norm)[:, None]) + (B * (g_in / norm)[:, None])
    T = min(int(tail * sr), len(x) - s)
    tail_part = x[s:s + T].copy()
    nf = min(len(tail_part), int(0.25 * sr))
    tail_part[-nf:] *= raised_cos_fade(nf)[:, None]
    y = np.concatenate([x[s0:e - X], blend, tail_part])
    loop_start = s - s0
    loop_end = e - s0 - 1
    return y, loop_start, loop_end, rho


def seam_report(y, sr, ls, le, xfade_frames=0):
    """Measure the loop's seam as the Sampler plays it (the loop played three times): the sharpest change
    (2nd difference) in the 4 ms around each seam against the same measure at every point of the loop body (its
    99th percentile), and the level change across the seam (50 ms each side) against the level changes inside
    the body. Ratios near or under 1 mean the seam is no different from the sound itself: no click, no bump."""
    body = y[ls:le + 1]
    played = np.concatenate([y[:le + 1], body, body])
    seams = [le + 1, le + 1 + len(body)]
    hp = np.abs(np.diff(played, n=2, axis=0)).max(axis=1)
    w = int(0.002 * sr)
    # max over 4 ms windows, every 1 ms, inside the first pass of the loop
    step = max(1, int(0.001 * sr))
    starts = np.arange(ls + w, le - w, step)
    wmax = np.array([hp[p - w:p + w].max() for p in starts])
    ref = np.percentile(wmax, 99) + 1e-12
    click = max(hp[p - w:p + w].max() for p in seams) / ref
    win = int(0.05 * sr)
    c = np.concatenate([[0.0], np.cumsum((played ** 2).sum(axis=1))])

    def jump(p):
        a = (c[p] - c[p - win]) / win
        b = (c[p + win] - c[p]) / win
        return abs(10 * math.log10((a + 1e-20) / (b + 1e-20)))
    # the crossfade baked in before the end, and the seam: every level change there against the rest of the loop
    blend_lo = le - xfade_frames - win if xfade_frames else le - win
    pos = list(range(ls + win, le - win, int(0.01 * sr)))
    inner = [jump(p) for p in pos if p < blend_lo]
    ref_j = float(np.percentile(inner, 95)) if inner else 1.0
    jmax = max([jump(p) for p in range(max(ls + win, blend_lo), le + 1, int(0.01 * sr))] + [jump(p) for p in seams])
    return {"click_ratio": round(float(click), 3), "level_jump_db": round(jmax, 2),
            "jump_ratio": round(jmax / (ref_j + 1e-9), 2), "inner_jump_p95_db": round(ref_j, 2)}


# --- writing -----------------------------------------------------------------------------------------

def write16(path, y, sr, rng):
    """16-bit WAV with TPDF dither."""
    q = 32767.0
    d = (rng.random(y.shape) - rng.random(y.shape))
    z = np.clip(np.round(y * q + d), -32768, 32767).astype(np.int16)
    sf.write(path, z, sr, subtype="PCM_16")
