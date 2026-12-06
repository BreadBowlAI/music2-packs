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
