"""Prepare each instrument's recordings and write its SFZ.

  build.py stage <vsco folder> <stage folder> [pack|id ...]

For every instrument (defs.py): read its file names (note, layer, take), measure each recording's pitch, trim it,
loop it (held sounds), make it 16-bit, match levels, map the keys and velocities, and write
<stage>/<pack>/<id>/<id>.sfz beside samples/<id>/*.wav, and <id>.json with every measurement.
"""
import hashlib
import json
import math
import os
import re
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402
import defs  # noqa: E402

NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
DYN = {"ppp": 1, "pp": 2, "p": 3, "mp": 4, "mf": 5, "f": 6, "ff": 7, "fff": 8, "soft": 3, "quiet": 3, "loud": 7}
TARGET = -20.0  # LUFS (momentary): how loud a mezzo-forte note of every instrument is


def name_midi(fn):
    m = re.search(r"[_\-]([A-G])(#|b)?(-?\d)(?=[_\-.])", fn)
    if not m:
        return None
    n = NOTES[m.group(1)] + (1 if m.group(2) == "#" else -1 if m.group(2) == "b" else 0)
    return 12 * (int(m.group(3)) + 1) + n


def layer_of(fn, override):
    if override == "one":
        return 1
    if isinstance(override, int):
        return override
    m = re.search(r"_v(\d+)(?=[_.])", fn)
    if m:
        return int(m.group(1))
    m = re.search(r"_(ppp|pp|p|mp|mf|f|ff|fff|soft|quiet|loud)(?=[_.])", fn)
    if m:
        return DYN[m.group(1)]
    return 1


def take_of(fn):
    m = re.search(r"_rr(\d+)", fn, re.I)
    if m:
        return int(m.group(1))
    m = re.search(r"_v\d+_(\d+)(?=[_.])", fn)
    if m:
        return int(m.group(1))
    m = re.search(r"(?:staccato|sustain)(\d+)\.", fn)
    if m:
        return int(m.group(1))
    m = re.search(r"_(\d+)\.wav$", fn)
    if m:
        return int(m.group(1))
    return 1


def collect(inst, vsco):
    """The recordings an instrument plays, as dicts: path, group (a note or a drum), layer, take."""
    out = []
    if inst["kind"] == "kit":
        folder = os.path.join(vsco, defs.P)
        files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".wav"))
        for key, name, rx, lrx, grp, off in defs.KIT:
            got = [f for f in files if re.search(rx, f)]
            if not got:
                raise SystemExit(f"kit key {key} ({name}): no file matches {rx}")
            for f in got:
                if lrx:
                    tok = re.search(lrx, f).group(1)
                    lay = int(tok) if tok.isdigit() else DYN[tok]
                else:
                    lay = 1
                out.append(dict(path=os.path.join(folder, f), file=f, group=key, layer=lay, take=f, kit=(key, name, grp, off)))
        return out
    for folder, rx, override in inst["sources"]:
        d = os.path.join(vsco, folder)
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith(".wav") or not re.search(rx, f):
                continue
            if inst["pitch"] == "timpani":
                g = int(re.match(r"Timpani(\d)", f).group(1))
            else:
                g = name_midi(f)
                if g is None:
                    raise SystemExit(f"{inst['id']}: no note in the name {f}")
            t = take_of(f)
            if inst.get("takes") and t > inst["takes"]:
                continue
            out.append(dict(path=os.path.join(d, f), file=f, group=g, layer=layer_of(f, override), take=t))
    return out


def rng_for(name):
    return np.random.default_rng(int(hashlib.sha256(name.encode()).hexdigest()[:8], 16))


def process(job):
    """Measure and prepare one recording. Returns its measurements; writes nothing (the audio comes back)."""
    inst, s = job
    x, sr = A.load(s["path"])
    kind = inst["kind"]
    s0 = A.onset(x, sr)
    res = dict(file=s["file"], sr=sr, onset_ms=round(1000 * s0 / sr, 1), src_frames=len(x))
    # --- pitch
    pm = inst["pitch"]
    if pm != "none":
        if kind in ("sustain", "roll"):
            sp = A.steady_span(x, sr, s0)
            a = sp[0] if sp else s0 + int(0.3 * sr)
            b = min(len(x), a + int(2.0 * sr))
        elif kind == "short":
            a, b = s0 + int(0.02 * sr), min(len(x), s0 + int(0.5 * sr))
        else:
            a, b = s0 + int(0.03 * sr), min(len(x), s0 + int(0.8 * sr))
        if pm == "harmonic":
            m, det = A.measure_pitch(x, sr, a, b, s["group"], octaves=(-1, 0, 1, 2), mode="harmonic")
        elif pm == "peak":
            m, det = A.measure_pitch(x, sr, a, b, s["group"], octaves=(-1, 0, 1, 2), mode="peak")
        elif pm == "bell":
            mag, df = A.spectrum(x, sr, s0 + int(0.05 * sr), min(len(x), s0 + int(1.5 * sr)))
            f, _ = A.peak_near(mag, df, A.hz(s["group"] + 12), 80)
            m, det = 69 + 12 * math.log2(f / 440) - 12, {"partial_hz": f}
        elif pm == "timpani":
            t0, t1 = (1.0, 5.0) if kind == "roll" else (0.05, 1.5)
            mag, df = A.spectrum(x, sr, s0 + int(t0 * sr), min(len(x), s0 + int(t1 * sr)), nfft=1 << 19)
            m, det = timpani_scan(mag, df, A.hz(defs.TIMPANI[s["group"]])), {"near": defs.TIMPANI[s["group"]]}
        res["measured"] = m
        res["pitch_detail"] = {k: (v if not isinstance(v, float) else round(v, 3)) for k, v in det.items() if k != "scores"}
    # --- the prepared audio
    if kind in ("sustain", "roll"):
        xf = inst.get("xfade", 0.12)
        loop = None
        lmin0 = inst.get("loop_min", 1.0)
        # first in the 2.4 s after the attack (a short file); only when no clean loop is there, further on
        for window, lmin, lmax in ((2.4, lmin0, 2.2), (4.0, 0.8, 3.0)):
            cand = A.find_loop(x, sr, s0, min_len=lmin, max_len=max(lmax, lmin + 0.5), xfade=xf, window=window)
            if cand and (loop is None or cand[2] > loop[2] + 0.05):
                loop = cand
            if loop and loop[3] <= 1.0 and loop[4] >= 0.4:
                break
        if loop and loop[3] > 1.5:
            loop = None  # no clean loop: the note fades as its recording does
        if loop:
            ls, le, score, ld, ncc = loop
            tail = max(0.6, inst["release"] + 0.35)
            y, lstart, lend, rho = A.build_loop_file(x, sr, s0, ls, le, xf, tail)
            seam = A.seam_report(y, sr, lstart, lend, int(xf * sr))
            res["loop"] = [int(lstart), int(lend)]
            res["loop_info"] = dict(len_s=round((le - ls) / sr, 3), ncc=round(float(ncc), 3), level_diff_db=round(ld, 2),
                                    rho=round(rho, 3), **seam)
        else:
            end = A.tail_end(x[s0:], sr) + s0
            y = x[s0:end].copy()
            n = min(len(y), int(0.2 * sr))
            y[-n:] *= A.raised_cos_fade(n)[:, None]
            res["loop"] = None
    else:
        # short notes end where their room has faded 50 dB under the note; ringing ones at 60 dB, or at `cap`
        end = A.tail_end(x[s0:], sr, rel_db=-50.0 if kind == "short" else -60.0) + s0
        cap = inst.get("cap", {"short": 3.0, "ring": 10.0, "kit": 12.0}[kind])
        fade = {"short": 0.05, "ring": 0.3, "kit": 0.3}[kind] if s0 + int(cap * sr) >= end else 0.6
        end = min(end, s0 + int(cap * sr))
        y = x[s0:end].copy()
        n = min(len(y), int(fade * sr))
        y[-n:] *= A.raised_cos_fade(n)[:, None]
    # a short fade in, so a recording that starts above zero doesn't click
    nin = max(1, int((0.001 if s0 > 0 else 0.0003) * sr))
    y[:nin] *= (1 - A.raised_cos_fade(nin))[:, None]
    peak = float(np.abs(y).max())
    res["peak_db"] = round(20 * math.log10(peak + 1e-20), 2)
    res["loudness"] = round(A.loudness_of(y, sr, "sustain" if kind in ("sustain", "roll") else "short"), 2)
    res["frames"] = len(y)
    res["channels"] = y.shape[1]
    # normalise to -1 dBFS for 16 bits; the region's volume gives the level back
    g = 10 ** (-1 / 20) / peak
    res["norm_db"] = round(20 * math.log10(g), 3)
    res["audio"] = (y * g).astype(np.float32)
    return res


def timpani_scan(mag, df, h):
    """A drum's principal mode within 1.5 semitones of `h`: the frequency whose own peak (twice) and the strongest
    peaks near 1.5 and 2 times it (a drum's overtones sit near, not on, those) hold the most, in 2-cent steps."""
    best = None
    for c in np.arange(-150, 151, 2):
        f = h * 2 ** (c / 1200)
        m1 = mag[int(f * 2 ** (-10 / 1200) / df):int(f * 2 ** (10 / 1200) / df) + 1].max()
        m2 = mag[int(1.44 * f / df):int(1.56 * f / df) + 1].max()
        m3 = mag[int(1.88 * f / df):int(2.05 * f / df) + 1].max()
        sc = 2 * m1 + m2 + m3
        if best is None or sc > best[0]:
            best = (sc, f)
    f, _ = A.peak_near(mag, df, best[1], 12)
    return 69 + 12 * math.log2(f / 440)


def timpani_pitch(x, sr, s0):
    """A timpani's pitch: its principal mode, the one whose overtones sit near 1.5 and 2 times it."""
    from scipy.signal import find_peaks
    mag, df = A.spectrum(x, sr, s0 + int(0.05 * sr), min(len(x), s0 + int(1.5 * sr)))
    lo, hi = int(60 / df), int(280 / df)
    pk, _ = find_peaks(mag[lo:hi], distance=max(1, int(5 / df)))
    pk = pk + lo
    best = None
    for k in pk:
        f = k * df
        # the principal counts twice; its overtones are found within 5% of 1.5 and 1.95 times it (a drum's overtones
        # are near, not on, those ratios)
        sc = 2 * mag[k]
        for r in (1.5, 1.95):
            a, b = int(f * r * 0.95 / df), int(f * r * 1.05 / df) + 1
            sc += mag[a:b].max()
        if best is None or sc > best[0]:
            best = (sc, f)
    f, _ = A.peak_near(mag, df, best[1], 20)
    return 69 + 12 * math.log2(f / 440), {"hz": f}


def vel_bounds(i, n):
    lo = (i * 127) // n + 1
    hi = ((i + 1) * 127) // n
    return lo, hi


def velocity_amount(n):
    return {1: 0.8, 2: 0.7, 3: 0.6}.get(n, 0.5)


def plan(inst, samples, results):
    """Roots, tunes, keys, velocities and volumes for every region; the instrument's level. Returns (regions,
    instrument values, a report)."""
    rep = {"warnings": []}
    for s, r in zip(samples, results):
        s.update(r)
    kind = inst["kind"]
    # layers: rank the layer tokens; drop a layer that fewer than 3 in 10 notes have (unless it is all there is)
    groups = sorted({s["group"] for s in samples})
    if kind == "kit":
        return plan_kit(inst, samples, rep)
    toks = sorted({s["layer"] for s in samples})
    have = {t: {s["group"] for s in samples if s["layer"] == t} for t in toks}
    kept = [t for t in toks if len(have[t]) >= 0.3 * len(groups)]
    dropped = [t for t in toks if t not in kept]
    if dropped:
        rep["dropped_layers"] = {str(t): sorted(A.midi_name(g) if inst["pitch"] != "timpani" else g for g in have[t]) for t in dropped}
        # a note that only a dropped layer has keeps it, as the nearest kept layer (never lose a note)
        for s in samples:
            if s["layer"] in dropped and not any(s["group"] in have[k] for k in kept):
                s["layer"] = min(kept, key=lambda k: (abs(k - s["layer"]), -k))
                rep.setdefault("moved_layers", []).append(s["file"])
        samples = [s for s in samples if s["layer"] in kept]
    rank = {t: i for i, t in enumerate(kept)}
    nl = len(kept)
    for s in samples:
        s["L"] = rank[s["layer"]]
    # roots and tunes
    if inst["pitch"] == "timpani":
        # one drum is one pitch: its hits' median (a soft hit's principal mode can hide under the others)
        root_of, pitch_of = {}, {}
        for g in groups:
            ms = [s["measured"] for s in samples if s["group"] == g]
            pitch_of[g] = float(np.median(ms))
            root_of[g] = int(round(pitch_of[g]))
            for s in samples:
                if kind != "roll" and s["group"] == g and abs(s["measured"] - pitch_of[g]) > 0.3:
                    rep["warnings"].append(f"{s['file']}: measured {s['measured']:.2f}, its drum {pitch_of[g]:.2f}: the drum's pitch is used")
        for s in samples:
            s["root"] = root_of[s["group"]]
            if kind != "roll":
                s["measured"] = pitch_of[s["group"]]  # a hit: the drum's one pitch
            # a roll: each take its own (a drum's pitch rises as it's played harder, and the rolls were tuned apart)
    else:
        offs = [round(s["measured"]) - s["group"] for s in samples]
        off = int(np.median(offs))
        off = 12 * int(round(off / 12))
        rep["octave_offset"] = off
        for s in samples:
            s["root"] = s["group"] + off
            per = s.get("pitch_detail", {}).get("per_oct", {})
            if (off // 12) in per:
                s["measured"] = per[off // 12]
            d = s["measured"] - s["root"]
            if 0.5 < abs(d) < 0.75:
                # between two notes: a measurement not to trust (a short, low note). Its name holds, untuned
                rep["warnings"].append(f"{s['file']}: measured {d * 100:+.0f} cents off {A.midi_name(s['root'])}, "
                                       "too far to trust: played as named, untuned")
                s["measured"] = float(s["root"])
            elif abs(d) >= 0.75:
                # named a semitone (or two) off its real note: it plays where it sounds
                named = s["root"]
                s["root"] = int(round(s["measured"]))
                rep["warnings"].append(f"{s['file']}: named {A.midi_name(named)}, sounds {A.midi_name(s['root'])} "
                                       f"({(s['measured'] - s['root']) * 100:+.0f} cents): played as {A.midi_name(s['root'])}")
    for s in samples:
        d = s["measured"] - s["root"]
        s["cents_off"] = round(d * 100, 1)
        s["tune"] = int(round(-d * 100)) if abs(d * 100) > 5 else 0
    # keys: each note to its nearest sampled root (a tie goes to the higher one: played down sounds better)
    roots = sorted({s["root"] for s in samples})
    lo_end, hi_end = inst.get("range", (roots[0] - 2, roots[-1] + 2))
    keys = {}
    for k in range(lo_end, hi_end + 1):
        best = min(roots, key=lambda r: (abs(r - k), -r))
        keys.setdefault(best, []).append(k)
    rep["max_stretch"] = max(abs(k - r) for r, ks in keys.items() for k in ks)
    rep["range"] = [A.midi_name(lo_end), A.midi_name(hi_end)]
    # levels: within a layer, smooth single notes far from their neighbours; between layers, keep 4 to 10 dB
    by = {}
    for s in samples:
        by.setdefault((s["L"], s["root"]), []).append(s)
    corr = {}
    for L in range(nl):
        rs = sorted(r for (l2, r) in by if l2 == L)
        lv = {r: float(np.mean([s["loudness"] for s in by[(L, r)]])) for r in rs}
        # every note halfway to the layer's median loudness (at most 6 dB): a melody across the range stays even,
        # and the register's own colour (a flute's soft low notes) is kept in part
        mlay = float(np.median(list(lv.values())))
        for r in rs:
            corr[(L, r)] = max(-6.0, min(6.0, 0.5 * (mlay - lv[r])))
    med = []
    for L in range(nl):
        vals = [s["loudness"] + corr[(L, s["root"])] for s in samples if s["L"] == L]
        med.append(float(np.median(vals)))
    newm = list(med)
    for L in range(nl - 2, -1, -1):
        gap = newm[L + 1] - med[L]
        want = min(max(gap, 3.0), 6.0)
        newm[L] = newm[L + 1] - want
    loff = [newm[L] - med[L] for L in range(nl)]
    rep["layer_loudness"] = [round(v, 1) for v in med]
    rep["layer_offsets_db"] = [round(v, 1) for v in loff]
    v = inst.get("velocity", velocity_amount(nl))
    l80 = next(L for L in range(nl) if vel_bounds(L, nl)[0] <= 80 <= vel_bounds(L, nl)[1])
    p80 = newm[l80] + 20 * math.log10(1 - v + v * 80 / 127)
    want = TARGET - p80
    # a note at its layer's top velocity must stay under -1 dBFS: the level comes down when one in ten of the loudest
    # layer's notes would go over; a single note still over is turned down on its own (its region's volume)
    def at_top(s):
        return s["peak_db"] + corr[(s["L"], s["root"])] + loff[s["L"]] + 20 * math.log10(1 - v + v * vel_bounds(s["L"], nl)[1] / 127)
    tops = [at_top(s) for s in samples if s["L"] == nl - 1]
    top = float(np.percentile(tops, 90))
    if top + want > -2.0:
        rep["warnings"].append(f"level held {top + want + 2.0:.1f} dB under the target so a full-velocity note stays under -2 dBFS")
        want = -2.0 - top
    # a three-note chord at velocity 0.8 must not clip
    l102 = next(L for L in range(nl) if vel_bounds(L, nl)[0] <= 102 <= vel_bounds(L, nl)[1])
    at08 = [s["peak_db"] + corr[(s["L"], s["root"])] + loff[s["L"]] + 20 * math.log10(1 - v + v * 0.8)
            for s in samples if s["L"] == l102]
    p08 = float(np.percentile(at08, 90))
    # (a held sound's peaks line up sooner or later: 7 dB; a short or struck note's peak comes once: 5 dB)
    room = -8.0 if kind in ("sustain", "roll") else -7.0
    if p08 + want > room:
        rep["warnings"].append(f"level held {p08 + want - room:.1f} dB more so a chord at velocity 0.8 doesn't clip")
        want = room - p08
    level = max(-24.0, min(12.0, round(want * 2) / 2))
    resid = want - level
    rep["level"] = level
    rep["mf_loudness"] = round(p80 + want, 1)
    rep["peak_full_velocity_db"] = round(top + want, 1)
    capped = {}
    for s in samples:
        over = at_top(s) + want - (-2.0)
        if over > 0:
            capped[s["file"]] = round(over, 1)
    if capped:
        rep["capped"] = capped
    regions = []
    gnotes = sorted(keys)
    for r in gnotes:
        ks = keys[r]
        for L in range(nl):
            src = [s for s in samples if s["root"] == r and s["L"] == L]
            if not src:
                # this note lacks the layer: the nearest layer it has (a tie goes to the louder)
                have_l = sorted({s["L"] for s in samples if s["root"] == r})
                Lb = min(have_l, key=lambda q: (abs(q - L), -q))
                src = [s for s in samples if s["root"] == r and s["L"] == Lb]
                rep.setdefault("borrowed", []).append(f"{A.midi_name(r)} layer {L + 1} plays layer {Lb + 1}")
            src = sorted(src, key=lambda s: s["take"])
            vlo, vhi = vel_bounds(L, nl)
            for t, s in enumerate(src):
                vol = -s["norm_db"] + corr[(s["L"], r)] + loff[s["L"]] + resid - rep.get("capped", {}).get(s["file"], 0.0)
                regions.append(dict(sample=s.get("out"), lokey=min(ks), hikey=max(ks), key=r, lovel=vlo, hivel=vhi,
                                    tune=s["tune"], volume=round(vol, 2), seq=(t + 1, len(src)) if len(src) > 1 else None,
                                    loop=s.get("loop")))
    vals = dict(level=level, velocity=v, release=inst["release"], mode="gate" if kind in ("sustain", "roll") else "oneshot",
                voices=inst.get("voices", 32))
    return regions, vals, rep


def plan_kit(inst, samples, rep):
    regions = []
    rep["pieces"] = {}
    for key, name, rx, lrx, grp, off in defs.KIT:
        ss = [s for s in samples if s["group"] == key]
        toks = sorted({s["layer"] for s in ss})
        nl = len(toks)
        rank = {t: i for i, t in enumerate(toks)}
        med = []
        for t in toks:
            med.append(float(np.median([s["loudness"] for s in ss if s["layer"] == t])))
        newm = list(med)
        for L in range(nl - 2, -1, -1):
            newm[L] = newm[L + 1] - min(max(newm[L + 1] - med[L], 4.0), 8.0)
        loff = [newm[L] - med[L] for L in range(nl)]
        v = 0.5
        l80 = next(L for L in range(nl) if vel_bounds(L, nl)[0] <= 80 <= vel_bounds(L, nl)[1])
        p80 = newm[l80] + 20 * math.log10(1 - v + v * 80 / 127)
        want = TARGET - p80
        top = max(s["peak_db"] + loff[rank[s["layer"]]] for s in ss if rank[s["layer"]] == nl - 1)
        # pieces sound together (a crash on a bass drum): one at full velocity peaks at -6 dBFS at most
        if top + want > -6.0:
            want = -6.0 - top
        rep["pieces"][key] = dict(name=name, layers=nl, mf_loudness=round(p80 + want, 1), peak_full=round(top + want, 1))
        for L, t in enumerate(toks):
            src = sorted([s for s in ss if s["layer"] == t], key=lambda s: s["file"])
            vlo, vhi = vel_bounds(L, nl)
            for i, s in enumerate(src):
                regions.append(dict(sample=s["out"], lokey=key, hikey=key, key=key, lovel=vlo, hivel=vhi, tune=0,
                                    volume=round(-s["norm_db"] + loff[L] + want, 2),
                                    seq=(i + 1, len(src)) if len(src) > 1 else None, loop=None, group=grp, off_by=off))
    # one velocity amount for the whole kit (the Sampler has one): 0.5, with the layers
    vals = dict(level=0.0, velocity=0.5, release=inst["release"], mode="oneshot", voices=inst.get("voices", 64))
    return regions, vals, rep


def out_name(inst, s):
    if inst["kind"] == "kit":
        key, name, _, _ = s["kit"]
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        base = os.path.splitext(s["file"])[0]
        tok = re.sub(r"[^A-Za-z0-9]+", "-", base).strip("-")
        return f"samples/{inst['id']}/{key}-{slug}-{tok}.wav"
    return None


def write_sfz(path, inst, regions, vals):
    lines = [
        f"// {inst['label']}: {inst['desc']}",
        "// Recordings: VSCO 2 Community Edition by Versilian Studios (Sam Gossner, Simon Dalzell; sample cutting by",
        "// Elan Hickler / Soundemote), CC0 1.0. Prepared for music2: pitch measured and tuned, trimmed, looped, 16-bit.",
        "",
        "<global>",
        "ampeg_attack=0",
        f"ampeg_release={vals['release']}",
        f"amp_veltrack={int(round(vals['velocity'] * 100))}",
    ]
    if vals["mode"] == "oneshot":
        lines.append("loop_mode=one_shot")
    for r in regions:
        lines.append("")
        lines.append("<region>")
        lines.append(f"sample={r['sample']}")
        lines.append(f"lokey={r['lokey']} hikey={r['hikey']} pitch_keycenter={r['key']}")
        lines.append(f"lovel={r['lovel']} hivel={r['hivel']}")
        if r["tune"]:
            lines.append(f"tune={r['tune']}")
        lines.append(f"volume={r['volume']}")
        if r["seq"]:
            lines.append(f"seq_length={r['seq'][1]} seq_position={r['seq'][0]}")
        if r.get("loop"):
            lines.append(f"loop_mode=loop_sustain loop_start={r['loop'][0]} loop_end={r['loop'][1]}")
        if r.get("group"):
            lines.append(f"group={r['group']}")
        if r.get("off_by"):
            lines.append(f"off_by={r['off_by']}")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


def stage(vsco, out, which):
    insts = [i for i in defs.INSTRUMENTS if (not which or i["pack"] in which or i["id"] in which) and not i.get("left_out")]
    jobs, owners = [], []
    allsamples = {}
    for inst in insts:
        ss = collect(inst, vsco)
        allsamples[inst["id"]] = ss
        for s in ss:
            jobs.append((inst, s))
    print(f"{len(insts)} instruments, {len(jobs)} recordings", flush=True)
    with Pool(int(os.environ.get("JOBS", "12"))) as pool:
        results = pool.map(process, jobs, chunksize=1)
    k = 0
    for inst in insts:
        ss = allsamples[inst["id"]]
        rs = results[k:k + len(ss)]
        k += len(ss)
        d = os.path.join(out, inst["pack"], inst["id"])
        os.makedirs(os.path.join(d, "samples", inst["id"]), exist_ok=True)
        regions, vals, rep = plan(inst, ss, rs) if inst["kind"] != "kit" else (None, None, None)
        if inst["kind"] == "kit":
            for s, r in zip(ss, rs):
                s.update(r)
        # file names now that roots and layers are known
        for s in ss:
            if inst["kind"] == "kit":
                s["out"] = out_name(inst, s)
            else:
                if "L" not in s:
                    s["out"] = None
                    continue
                s["out"] = f"samples/{inst['id']}/{inst['id']}-{A.midi_name(s['root'])}-v{s['L'] + 1}-{s['take']}.wav"
        if inst["kind"] == "kit":
            regions, vals, rep = plan_kit(inst, ss, {"warnings": []})
        else:
            regions, vals, rep = plan(inst, ss, rs)  # again, now with the names
        used = {r["sample"] for r in regions}
        nbytes = 0
        nsamp = 0
        for s in ss:
            if s.get("out") in used:
                a = s.pop("audio")
                A.write16(os.path.join(d, s["out"]), a.astype(np.float64), s["sr"], rng_for(s["out"]))
                nbytes += os.path.getsize(os.path.join(d, s["out"]))
                nsamp += a.shape[0] * a.shape[1]
            else:
                s.pop("audio", None)
        write_sfz(os.path.join(d, f"{inst['id']}.sfz"), inst, regions, vals)
        rep.update(id=inst["id"], label=inst["label"], values=vals, files=len(used), disk_mb=round(nbytes / 1e6, 1),
                   decoded_mb=round(nsamp * 4 / 1e6, 1), samples=nsamp, regions=len(regions))
        rep["recordings"] = [{k2: v2 for k2, v2 in s.items() if k2 not in ("audio", "path")} for s in ss]
        with open(os.path.join(d, f"{inst['id']}.json"), "w") as f:
            json.dump(rep, f, indent=1, default=lambda o: o if not isinstance(o, np.generic) else o.item())
        loops = [s.get("loop_info") for s in ss if s.get("loop_info")]
        noloop = [s["file"] for s in ss if inst["kind"] in ("sustain", "roll") and s.get("out") in used and not s.get("loop")]
        extra = ""
        if loops:
            extra = (f" loops: worst click {max(l['click_ratio'] for l in loops):.2f} jump {max(l['level_jump_db'] for l in loops):.2f} dB (x{max(l['jump_ratio'] for l in loops):.2f})"
                     f" ncc min {min(l['ncc'] for l in loops):.2f} len {min(l['len_s'] for l in loops):.1f}-{max(l['len_s'] for l in loops):.1f}s")
        print(f"{inst['id']:24s} files={len(used):3d} disk={rep['disk_mb']:6.1f}MB decoded={rep['decoded_mb']:6.1f}MB "
              f"level={vals['level']:+5.1f} mf={rep.get('mf_loudness')} peak127={rep.get('peak_full_velocity_db')} "
              f"stretch={rep.get('max_stretch')} offs={rep.get('octave_offset')}{extra}"
              + (f" NO LOOP: {noloop}" if noloop else ""), flush=True)
        if rep.get("capped"):
            print(f"   {len(rep['capped'])} notes turned down on their own so they stay under -1 dBFS: {rep['capped']}")
        for w in rep["warnings"]:
            print("   !", w)
        if rep.get("dropped_layers"):
            print("   dropped layers:", rep["dropped_layers"])


if __name__ == "__main__":
    if sys.argv[1] == "stage":
        stage(sys.argv[2], sys.argv[3], sys.argv[4:])
