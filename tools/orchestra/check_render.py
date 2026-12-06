"""Measure a demo render, instrument by instrument, from its plan (demo.py): peaks, loudness, every note's pitch
against its key, how the velocity notes' loudness and brightness rise, clicks in held notes, and silence at the end.

  check_render.py <render.wav> <plan.json> [--json out.json]
"""
import json
import math
import sys
import os

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402

BEAT = 0.5


def db(v):
    return 20 * math.log10(max(v, 1e-12))


def centroid(seg, sr):
    m = seg.mean(axis=1)
    w = np.hanning(len(m))
    sp = np.abs(np.fft.rfft(m * w))
    f = np.fft.rfftfreq(len(m), 1 / sr)
    return float((sp * f).sum() / (sp.sum() + 1e-20))


def note_pitch(x, sr, a, b, key):
    """The pitch of one note, near its key: harmonic peaks; returns cents off the key."""
    if b - a < int(0.08 * sr):
        return None
    mag, df = A.spectrum(x, sr, a, b, nfft=1 << 17)
    f0, tot, _ = A.harmonic_pitch(mag, df, A.hz(key), nh=8, cents=60)
    if tot <= 0:
        return None
    return 1200 * math.log2(f0 / A.hz(key))


def clicks(x, sr, a, b):
    """Spikes in the sharpest change (2nd difference) against the note's own, over 4 ms windows: the worst ratio to
    the 99th percentile of the windows around it."""
    hp = np.abs(np.diff(x[a:b], n=2, axis=0)).max(axis=1)
    w = int(0.004 * sr)
    n = len(hp) // w
    if n < 20:
        return None
    m = hp[:n * w].reshape(n, w).max(axis=1)
    ref = np.percentile(m, 99)
    return float(m.max() / (ref + 1e-12)), float(np.argmax(m) * w / sr)


def hf_ratio(x, sr, a, b):
    """Sharp-click finder: energy above 12 kHz in 0.5 ms frames against its median over the 100 ms around.
    Calibrated on a held violin note: a 0.01 step (-40 dBFS) reads about 8; the bow's own noise reads 3 to 60."""
    sos = signal.butter(4, 12000, "hp", fs=sr, output="sos")
    pre = min(a, int(0.1 * sr))
    y = signal.sosfilt(sos, x[a - pre:b], axis=0)[pre:]
    e = (y ** 2).sum(axis=1)
    w = int(0.0005 * sr)
    n = len(e) // w
    f = e[:n * w].reshape(n, w).mean(axis=1)
    med = signal.medfilt(f, 201)
    return f / (med + 1e-15), w


def seams(stage, pack, inst, key, vel, sr_out, length_s):
    """When the held note's loop wraps, in seconds from its start: from the SFZ the instrument was made from."""
    path = os.path.join(stage, pack, inst, inst + ".sfz")
    if not os.path.exists(path):
        return []
    v = max(1, min(127, int(round(vel * 127))))
    out = []
    for reg in open(path).read().split("<region>")[1:]:
        d = dict(kv.split("=", 1) for kv in reg.split() if "=" in kv)
        if "loop_start" not in d or not (int(d["lokey"]) <= key <= int(d["hikey"]) and int(d["lovel"]) <= v <= int(d["hivel"])):
            continue
        ratio = 2 ** ((key - int(d["pitch_keycenter"]) + int(d.get("tune", 0)) / 100) / 12)
        ls, le = int(d["loop_start"]), int(d["loop_end"])
        t = (le + 1) / 44100 / ratio
        while t < length_s:
            out.append(t)
            t += (le + 1 - ls) / 44100 / ratio
    return out


def main():
    path, plan_path = sys.argv[1:3]
    stage = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else None
    pack = os.path.basename(path).replace("-demo.wav", "")
    x, sr = A.load(path)
    plan = json.load(open(plan_path))
    out = []
    for p in plan:
        a, b = int(p["start_s"] * sr), min(len(x), int((p["start_s"] + p["seconds"]) * sr))
        seg = x[a:b]
        r = dict(id=p["id"], peak_db=round(db(np.abs(seg).max()), 2))
        mom = A.momentary(seg, sr)
        r["loudness_max"] = round(float(mom.max()), 1)
        pitched = p["kind"] != "kit"
        errs, lay = [], []
        for n in p["notes"]:
            na = a + int(n["start"] * BEAT * sr)
            nb = a + int((n["start"] + n["length"]) * BEAT * sr)
            nseg = x[na:nb]
            pk = db(np.abs(nseg).max()) if len(nseg) else -120
            if pitched and n["what"] in ("line", "held", "layer"):
                c = note_pitch(x, sr, na + int(0.06 * sr), min(nb, na + int(0.8 * sr)), n["pitch"])
                if c is not None:
                    errs.append((n["pitch"], round(c, 1)))
            if n["what"] == "layer":
                w = x[na:na + int(min(0.4, n["length"] * BEAT) * sr)]
                lay.append(dict(velocity=n["velocity"], peak_db=round(pk, 1),
                                loudness=round(float(A.momentary(w, sr, 0.2).max()), 1) if len(w) > int(0.2 * sr) else None,
                                centroid_hz=round(centroid(w, sr)) if len(w) > 256 else None))
            if n["what"] == "held":
                if stage:
                    ts = seams(stage, pack, p["id"], n["pitch"], n["velocity"], sr, n["length"] * BEAT)
                    if ts:
                        r_, w = hf_ratio(x, sr, na, nb)
                        near = [r_[max(0, int((t - 0.01) * sr / w)):int((t + 0.01) * sr / w) + 1].max() for t in ts]
                        r["seams"] = len(ts)
                        r["seam_click_ratio"] = round(float(max(near)), 1)
                        r["held_click_ratio_elsewhere"] = round(float(r_[int(0.05 * sr / w):].max()), 1)
                c = clicks(x, sr, na + int(0.05 * sr), nb)
                if c:
                    r["held_click_ratio"], r["held_click_at_s"] = round(c[0], 2), round(c[1], 3)
                # the held note's level over its last 2 s: a loop that holds stays level
                e, h = A.env_frames(x[nb - int(2.0 * sr):nb], sr, hop=0.05, win=0.1)
                r["held_level_range_db"] = round(db(e.max()) - db(e.min() + 1e-12), 1)
        if errs:
            r["pitch_cents_worst"] = max(errs, key=lambda e: abs(e[1]))
            r["pitch_cents_median_abs"] = round(float(np.median([abs(e[1]) for e in errs])), 1)
        r["layers"] = lay
        # the slot's last 0.5 s (after every release): how quiet
        tail = x[max(a, b - int(0.5 * sr)):b]
        r["slot_end_db"] = round(db(np.abs(tail).max()) if len(tail) else -120, 1)
        out.append(r)
        lay_s = " ".join(f"v{l['velocity']}:{l['loudness']}LU/{l['centroid_hz']}Hz" for l in lay)
        print(f"{p['id']:24s} peak {r['peak_db']:6.1f} dBFS  max {r['loudness_max']:6.1f} LUFS(M)  "
              f"pitch worst {r.get('pitch_cents_worst')} med {r.get('pitch_cents_median_abs')}  "
              f"seams {r.get('seams')} click x{r.get('seam_click_ratio')} (note's own x{r.get('held_click_ratio_elsewhere')}) range {r.get('held_level_range_db')} dB  end {r['slot_end_db']} dBFS\n"
              f"{'':24s} layers {lay_s}")
    whole = A.momentary(x, sr)
    print(f"whole: peak {db(np.abs(x).max()):.2f} dBFS, loudest momentary {whole.max():.1f} LUFS, "
          f"last 0.5 s peak {db(np.abs(x[-int(0.5 * sr):]).max()):.1f} dBFS")
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
