"""Processing for the recorded packs: trim, gain, loops, release tails, 16-bit WAV out."""
import math
import numpy as np
import soundfile as sf

def db(x):
    return 20 * math.log10(max(x, 1e-12))

def undb(d):
    return 10 ** (d / 20)

def read(path):
    x, sr = sf.read(path, dtype='float64', always_2d=True)
    return x, sr

def env_rms(m, sr, win_s=0.01):
    """RMS envelope of a mono signal, one value per frame (centred moving window)."""
    w = max(1, int(win_s * sr))
    p = np.convolve(m * m, np.ones(w) / w, mode='same')
    return np.sqrt(np.maximum(p, 0))

def noise_floor(m, sr):
    """The quietest 50 ms RMS of the recording: its noise floor."""
    e = env_rms(m, sr, 0.05)
    step = max(1, int(0.025 * sr))
    v = e[::step]
    v = v[v > 0]
    return float(np.percentile(v, 2)) if len(v) else 1e-9

def onset(x, sr, rel_db=-45.0):
    """First frame where the 1 ms RMS rises above rel_db under the peak (and well above the noise)."""
    m = np.abs(x).max(axis=1)
    e = env_rms(x.mean(axis=1) if x.shape[1] > 1 else x[:, 0], sr, 0.001)
    e = np.maximum(e, 0)
    pk = m.max()
    fl = noise_floor(x.mean(axis=1), sr)
    th = max(pk * undb(rel_db), fl * 4)
    idx = np.where(m > th)[0]
    return int(idx[0]) if len(idx) else 0

def trim(x, sr, lead_db=-45.0, pre_ms=4.0, fade_in_ms=1.0, tail_db=-66.0, fade_out_ms=40.0,
         max_s=None, max_fade_s=0.5, keep_end=False):
    """Cut leading silence (keeping pre_ms before the onset, faded in) and the tail where it falls
    under tail_db from the peak (or near the noise floor), faded out; max_s cuts longer files with a
    fade of max_fade_s. Returns (y, start frame in the source)."""
    o = onset(x, sr, lead_db)
    s = max(0, o - int(pre_ms * sr / 1000))
    y = x[s:].copy()
    if s > 0:
        n = min(len(y), max(1, int(fade_in_ms * sr / 1000)))
        y[:n] *= (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    if not keep_end:
        y = trim_end(y, sr, tail_db, fade_out_ms)
    if max_s and len(y) > int(max_s * sr):
        y = y[:int(max_s * sr)].copy()
        n = int(max_fade_s * sr)
        y[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    return y, s

def trim_end(y, sr, tail_db=-66.0, fade_out_ms=40.0, peak=None):
    """Cut the tail where it falls under tail_db from the peak (or near the noise floor), faded out."""
    mono = y.mean(axis=1)
    e = env_rms(mono, sr, 0.05)
    pk = peak if peak is not None else np.abs(y).max()
    fl = noise_floor(mono, sr)
    th = max(pk * undb(tail_db), fl * 1.5)
    above = np.where(e > th)[0]
    end = int(above[-1]) + 1 if len(above) else len(y)
    end = min(len(y), end + int(fade_out_ms * sr / 1000))
    y = y[:end].copy()
    n = min(len(y), int(fade_out_ms * sr / 1000))
    if n > 1:
        y[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    return y

def write16(path, y, sr):
    peak = np.abs(y).max()
    if peak > 1.0:
        raise ValueError(f"{path}: would clip ({db(peak):.2f} dBFS)")
    sf.write(path, y.astype(np.float64), sr, subtype='PCM_16')

def ncc(a, b):
    a = a - a.mean(); b = b - b.mean()
    d = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 0 else 0.0

def sustain_zone(y, sr):
    """Where the note holds steady: from after the attack to before it ends (frames)."""
    m = y.mean(axis=1)
    e = env_rms(m, sr, 0.03)
    top = e.max()
    loud = e[e > top * undb(-20)]
    if not len(loud):
        return None
    med = float(np.median(loud))
    first = int(np.argmax(e >= med * undb(-3)))
    a = max(first + int(0.25 * sr), int(0.25 * sr))
    above = np.where(e > med * undb(-6))[0]
    z_end = int(above[-1]) - int(0.08 * sr)
    if z_end - a < int(0.3 * sr):
        return None
    return a, z_end

def find_loop(y, sr, f0=None, min_len_s=0.4, max_len_s=3.0, zone=None, win_ms=12.0, min_score=0.5, n_ends=40):
    """A loop in the steady part: (start, end, score) with y[start+k] ~ y[end+1+k], end inclusive.
    Tries ends across the steady part and every start before each, by normalised cross-correlation
    of a short window around the seam (a few periods), on every channel; the levels at both seams
    must agree within 1.5 dB. None when no clean loop is found."""
    z = zone or sustain_zone(y, sr)
    if not z:
        return None
    a, b = z
    if b - a < int(min_len_s * sr):
        return None
    m = y.mean(axis=1)
    w = int(win_ms * sr / 1000)
    if f0:
        w = max(w, int(3 * sr / f0))
    w += w % 2
    e_env = env_rms(m, sr, 0.03)
    cands = []
    for e in np.linspace(a + int(min_len_s * sr), b, n_ends).astype(int):
        lo = max(a, e - int(max_len_s * sr))
        hi = e - int(min_len_s * sr)
        if hi <= lo or e + w // 2 > len(m) or lo - w // 2 < 0:
            continue
        tmpl = m[e - w // 2: e + w // 2]
        seg = m[lo - w // 2: hi + w // 2]
        n = len(seg)
        nfft = 1 << int(math.ceil(math.log2(n + w)))
        t = tmpl - tmpl.mean()
        tn = float((t * t).sum())
        if tn <= 0:
            continue
        cc = np.fft.irfft(np.fft.rfft(seg, nfft) * np.conj(np.fft.rfft(t, nfft)), nfft)[:n - w + 1]
        cs = np.concatenate([[0], np.cumsum(seg)])
        cs2 = np.concatenate([[0], np.cumsum(seg * seg)])
        sums = cs[w:] - cs[:-w]
        sq = cs2[w:] - cs2[:-w]
        var = np.maximum(sq - sums * sums / w, 1e-20)
        score = cc / np.sqrt(var * tn)
        for i in np.argsort(-score)[:8]:
            s = lo + int(i)
            if abs(db(e_env[e] / max(e_env[s], 1e-12))) > 1.5:
                continue
            cands.append((float(score[i]) + 0.01 * (e - s) / (max_len_s * sr), s, e))
    cands.sort(reverse=True)
    best = None
    for _, s, e in cands[:40]:
        chans = [ncc(y[s - w // 2: s + w // 2, c], y[e - w // 2: e + w // 2, c]) for c in range(y.shape[1])]
        sc = min(chans)
        if best is None or sc > best[2]:
            best = (s, e - 1, sc)
    if best is None or best[2] < min_score:
        return None
    return best

def seam_click(y, start, end, sr):
    """How big the jump at the loop's seam is, against the signal's own sample-to-sample steps
    around it: 1 is no click; over ~3 is audible."""
    m = y.mean(axis=1)
    n = int(0.005 * sr)
    joined = np.concatenate([m[end - n: end + 1], m[start: start + n]])
    d = np.abs(np.diff(joined))
    jump = d[n]
    typical = np.percentile(np.concatenate([d[:n - 1], d[n + 1:]]), 95) + 1e-12
    return float(jump / typical)

def bake_loop(y, s, e, sr, xfade_s=0.12, keep_after_s=0.3):
    """Make the loop [s, e] seamless and cut the file after it: the frames before `end` are faded
    (equal power) into the frames before `start`, so `end` runs into `start` as the recording runs
    on; after `end` the file goes on as it does after `start` (where a released note plays on),
    for keep_after_s, faded out. Returns the new recording; the loop keeps its frames."""
    L = int(min(xfade_s * sr, (e - s) / 3, s - 1))
    y = y.copy()
    if L > 8:
        g = np.linspace(0, 1, L)[:, None]
        # equal power for sound that differs at the two places; straight for sound that matches
        # (equal power would swell 3 dB there)
        c = ncc(y[e - L + 1: e + 1].mean(axis=1), y[s - L: s].mean(axis=1))
        if c > 0.5:
            a, b = 1 - g, g
        else:
            a = np.cos(g * math.pi / 2)
            b = np.sin(g * math.pi / 2)
        seg_end = y[e - L + 1: e + 1]
        seg_pre = y[s - L: s]
        y[e - L + 1: e + 1] = seg_end * a + seg_pre * b
    K = int(keep_after_s * sr)
    after = y[s: s + K].copy() if s + K <= e + 1 else y[s: e + 1].copy()
    n = len(after)
    if n > 1:
        after *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    return np.concatenate([y[:e + 1], after])

# ---- second round (inst2/guitars): loudness, clean starts, tails by decay ----

def _biquad_kw(sr):
    """BS.1770's K-weighting as two biquads at this rate (pyloudnorm's formulas)."""
    G, Q, fc = 3.99984385397, 0.7071752369554193, 1681.974450955533
    A = 10 ** (G / 40); w0 = 2 * math.pi * fc / sr; al = math.sin(w0) / (2 * Q); c = math.cos(w0)
    b1 = [A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
          A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al)]
    a1 = [(A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c),
          (A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al]
    fc2, Q2 = 38.13547087602444, 0.5003270373238773
    w2 = 2 * math.pi * fc2 / sr; al2 = math.sin(w2) / (2 * Q2)
    b2 = [1.0, -2.0, 1.0]; a2 = [1 + al2, -2 * math.cos(w2), 1 - al2]
    return (np.array(b1) / a1[0], np.array(a1) / a1[0]), (np.array(b2) / a2[0], np.array(a2) / a2[0])

def kweight(y, sr):
    from scipy.signal import lfilter
    (b1, a1), (b2, a2) = _biquad_kw(sr)
    return lfilter(b2, a2, lfilter(b1, a1, y, axis=0), axis=0)

def loudness(y, sr, start=0, dur_s=0.4):
    """K-weighted level (dB, LUFS-like, channels summed as BS.1770 does) of y[start: start + dur]."""
    seg = y[start: start + int(dur_s * sr)]
    if len(seg) < 16:
        return -120.0
    k = kweight(seg, sr)
    ms = float((k ** 2).mean(axis=0).sum())
    return -0.691 + 10 * math.log10(max(ms, 1e-20))

def clean_start(y, sr, fade_ms=1.5, abrupt_db=-50.0):
    """A recording that starts abruptly (its first frames above abrupt_db under its peak) fades in over
    fade_ms, a raised cosine, so its first sample doesn't click. Returns (y, faded?)."""
    pk = np.abs(y).max()
    n = max(2, int(fade_ms * sr / 1000))
    head = np.abs(y[:max(1, int(0.0005 * sr))]).max()
    if pk <= 0 or head <= pk * undb(abrupt_db):
        return y, False
    y = y.copy()
    y[:n] *= (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    return y, True

def decay_end(y, sr, below_db, floor_mult=2.0, win_s=0.05):
    """The frame after which the note stays under `below_db` from its loudest 50 ms (or under
    floor_mult × its noise floor): where its tail can end."""
    m = y.mean(axis=1)
    e = env_rms(m, sr, win_s)
    pk = e.max()
    fl = noise_floor(m, sr)
    th = max(pk * undb(below_db), fl * floor_mult)
    above = np.where(e > th)[0]
    return int(above[-1]) + 1 if len(above) else len(y)

def cut_tail(y, sr, end, fade_s):
    """Cut at `end`, the last fade_s faded out (raised cosine) so it ends in exact silence."""
    end = min(len(y), max(end, int(0.05 * sr)))
    y = y[:end].copy()
    n = min(len(y) - 1, int(fade_s * sr))
    if n > 1:
        y[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    y[-1:] = 0.0
    return y

def ar_fill(y, a, b, order=24, ctx=960):
    """Fill y[a:b] (one channel) from what is around it: an AR model (order `order`) fitted on `ctx` frames each
    side, and the missing frames the ones that make its prediction error smallest (least-squares AR
    interpolation): a click is replaced by what the sound would have done there."""
    from scipy.linalg import solve_toeplitz
    lo, hi = max(0, a - ctx), min(len(y), b + ctx)
    seg = y[lo:hi].astype(np.float64).copy()
    a0, b0 = a - lo, b - lo
    known = np.concatenate([seg[:a0], seg[b0:]])
    if len(known) < 4 * order:
        return y
    r = np.correlate(known, known, 'full')[len(known) - 1: len(known) + order]
    if r[0] <= 0:
        return y
    c = solve_toeplitz(r[:order] + 1e-9 * r[0], r[1:order + 1])
    h = np.concatenate([[1.0], -c])  # e[n] = sum h[k] x[n-k]
    n0, n1 = max(order, a0), min(len(seg), b0 + order)
    rows = n1 - n0
    m = b0 - a0
    Au = np.zeros((rows, m))
    ek = np.zeros(rows)
    for i, n in enumerate(range(n0, n1)):
        for k in range(order + 1):
            j = n - k
            if a0 <= j < b0:
                Au[i, j - a0] += h[k]
            else:
                ek[i] += h[k] * seg[j]
    xu = np.linalg.lstsq(Au, -ek, rcond=None)[0]
    out = y.copy()
    out[a:b] = xu
    return out

def declick(x, sr, after_s=0.06, ratio=30.0):
    """Repair clicks that look made, not played: a few frames whose second difference is over `ratio` times the
    usual around them (a step or a spike), after the attack; each is filled by ar_fill(). Returns (x, times)."""
    import importlib.util, os
    spec = importlib.util.spec_from_file_location('analyse2', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'analyse2.py'))
    an = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(an)
    m = x.mean(axis=1)
    o = onset(x, sr)
    fixed = []
    for t in an.clicks(x, sr, [o / sr, o / sr + 0.02, o / sr + 0.04]):
        if t < o / sr + after_s:
            continue
        a = int(t * sr)
        w0, w1 = max(2, a - int(0.01 * sr)), min(len(m) - 2, a + int(0.01 * sr))
        dd = np.abs(np.diff(m[w0:w1], 2))
        typ = np.median(dd) + 1e-15
        k = int(np.argmax(dd))
        if dd[k] < ratio * typ:
            continue
        # a string buzzing on the frets or the fingerboard is many such frames over a few ms: played, so kept
        ctx = np.abs(np.diff(m[max(2, a - int(0.03 * sr)): max(4, a - int(0.005 * sr))], 2))
        typ0 = np.median(ctx) + 1e-15 if len(ctx) else typ
        lo3, hi3 = max(0, w0 + k - int(0.003 * sr)), min(len(m) - 2, w0 + k + int(0.003 * sr))
        if (np.abs(np.diff(m[lo3:hi3], 2)) > 10 * typ0).sum() > 30:
            continue
        d = np.abs(np.diff(m[w0:w1]))
        big = np.flatnonzero(d > 6 * np.median(d))
        near = big[np.abs(big - k) < int(0.0015 * sr)]
        g0 = w0 + (int(near.min()) if len(near) else k) - 8
        g1 = w0 + (int(near.max()) if len(near) else k) + 10
        g1 = min(g1, g0 + 72)
        for ch in range(x.shape[1]):
            x[:, ch] = ar_fill(x[:, ch], g0, g1)
        fixed.append(round(t, 3))
    return x, fixed

def attack_start(x, sr, at_db=-20.0, below_db=-35.0, lead_ms=8.0):
    """Where a pluck's own attack begins, so a note sounds on time: the first frame whose 1 ms level reaches
    at_db under the peak (the attack itself), then back to where the level was last under below_db, no more
    than lead_ms before it. A pick or finger touching the string earlier (often 20 to 50 ms of quiet scrape) is
    left out: kept, it made the note late."""
    e = env_rms(x.mean(axis=1), sr, 0.001)
    pk = e.max()
    if pk <= 0:
        return 0
    t = int(np.argmax(e >= pk * undb(at_db)))
    lo = max(0, t - int(lead_ms * sr / 1000))
    quiet = np.flatnonzero(e[lo:t] < pk * undb(below_db))
    return lo + int(quiet[-1]) if len(quiet) else lo

def steps(x, sr, after_s=0.06, ratio=40.0, block_ms=10.0):
    """Isolated steps and spikes the LPC test can miss: in 10 ms blocks after the attack, a second difference over
    `ratio` times the block's median, with at most 4 such frames in the block (a buzz has many). Times in s."""
    m = x.mean(axis=1)
    d2 = np.abs(np.diff(m, 2))
    n = int(block_ms * sr / 1000)
    a0 = onset(x, sr) + int(after_s * sr)
    out = []
    for a in range(a0, len(d2) - n, n):
        blk = d2[a: a + n]
        med = np.median(blk) + 1e-15
        if blk.max() > ratio * med and (blk > 10 * med).sum() <= 4 and blk.max() > 1e-5:
            out.append((a + int(np.argmax(blk)) + 1) / sr)
    return out

def declick_steps(x, sr):
    """Fill each isolated step or spike steps() finds with ar_fill(), 8 frames before it to 10 after."""
    fixed = []
    for t in steps(x, sr):
        k = int(t * sr)
        for ch in range(x.shape[1]):
            x[:, ch] = ar_fill(x[:, ch], max(1, k - 8), min(len(x) - 1, k + 10))
        fixed.append(round(t, 3))
    return x, fixed
