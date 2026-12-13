"""Build @m2/grand-piano from the Salamander Grand Piano V3 (48 kHz, 24-bit): choose 8 of its 16
velocity layers, trim each recording's silence before the hammer, even its loudness across the
keys, cut its tail where it has died away (or at a length by key, faded), measure its pitch and
tune it to equal temperament, and write 16-bit FLACs and instruments/grand-piano.toml.

    python -I build.py <salamander 48khz24bit folder> <pack folder>
"""
import json, math, os, re, shutil, sys
from multiprocessing import Pool
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pianolib as P

SRC, PACK = sys.argv[1], sys.argv[2]
ID = 'grand-piano'
SR = 48000
EXT = os.environ.get('EXT', 'wav')         # the source's files: Salamander's WAVs, or FLACs

# The 8 layers kept, softest first, and the MIDI velocities each plays (from 1 to 127).
LAYERS = [1, 2, 4, 6, 9, 12, 14, 16]
VEL = [(1, 28), (29, 40), (41, 52), (53, 65), (66, 79), (80, 94), (95, 110), (111, 127)]
# The velocity curve: the level at velocity v (0 to 1) is CURVE * log10(v) dB from the loudest.
CURVE = 32.0
NOTES = list(range(21, 109, 3))          # A0, C1, D#1 ... C8: every minor third
REF_LUFS = -18.0                          # every recording evened to this (K-weighted, first 0.4 s)
PRE_MS, FADE_IN_MS = 2.0, 1.0             # kept before the hammer's onset, and faded in over

def cap_s(n):
    """The longest a recording is kept, by key: a held note in a pop song rings 4-8 s; the bass
    rings longest. Past this it fades out over its last quarter (at most 2.5 s)."""
    if n <= 40:
        return 10.0
    if n <= 60:
        return 10.0 - (n - 40) / 20 * 2.0      # 10 -> 8
    if n <= 84:
        return 8.0 - (n - 60) / 24 * 3.0       # 8 -> 5
    return 5.0

def treble_db(n):
    """Evened flat up to C6; the top octave and a third falls 2 dB to C8, as a piano's thins out."""
    return 0.0 if n <= 84 else -2.0 * (n - 84) / (108 - 84)

def highpass(x, sr, fc):
    """A 2nd-order high-pass (Butterworth, causal): Salamander's recordings were exported with no
    low cut, and carry rumble under 20 Hz (in some soft ones more than the note) and up to 100 Hz
    under the high notes, which the evening below would raise with the note."""
    from scipy.signal import butter, sosfilt
    sos = butter(2, fc / (sr / 2), btype='highpass', output='sos')
    return sosfilt(sos, x, axis=0)

def hp_hz(n):
    """Half the note's frequency (its fundamental loses 0.3 dB), at least 20 Hz and at most 100 Hz."""
    return max(20.0, min(0.5 * P.hz(n), 100.0))

def shelf(x, sr, f, g_db):
    """RBJ high shelf (slope 1) at f, g_db: tilts the tone brighter (g > 0) or darker."""
    from scipy.signal import lfilter
    A = 10 ** (g_db / 40)
    w = 2 * math.pi * f / sr
    cw, sw = math.cos(w), math.sin(w)
    al = sw / 2 * math.sqrt(2)
    b = [A * ((A + 1) + (A - 1) * cw + 2 * math.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * cw),
         A * ((A + 1) + (A - 1) * cw - 2 * math.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * cw + 2 * math.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * cw),
         (A + 1) - (A - 1) * cw - 2 * math.sqrt(A) * al]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)

TONE = {}   # (note, layer) -> the brightness (Hz) its neighbours say it should have; filled in main()

def brightness(job):
    """The first 0.3 s's spectral centroid of a recording, low-cut and trimmed as attack() does."""
    n, v = job
    x, sr = P.read(os.path.join(SRC, f"{P.name(n)}v{SUBST.get((n, v), v)}.{EXT}"))
    y, _, _ = trim(highpass(x, sr, hp_hz(n)), sr)
    return (n, v), P.centroid(y, sr, 0, int(0.3 * sr))

def tone_targets(cents_of):
    """For each kept recording, the brightness of its first 0.3 s that the two zones each side of it
    (same layer) predict on a straight line in log-frequency. Only where it is off by over 300 cents
    (about a fifth brighter or darker), from A1 to C7: C3 and F#3's soft layers in Salamander."""
    cen = {k: math.log2(c) for k, c in cents_of.items()}
    out = {}
    for v in LAYERS:
        for i, n in enumerate(NOTES):
            if n < 33 or n > 96:
                continue
            nb = [NOTES[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(NOTES)]
            xs = [(m, cen[(m, v)]) for m in nb]
            mx = sum(a for a, _ in xs) / len(xs); my = sum(b for _, b in xs) / len(xs)
            sl = sum((a - mx) * (b - my) for a, b in xs) / sum((a - mx) ** 2 for a, _ in xs)
            pred = my + sl * (n - mx)
            if abs(1200 * (cen[(n, v)] - pred)) > 300:
                out[(n, v)] = 2 ** pred
    return out

def match_tone(y, sr, n, target):
    """The shelf gain (at 4x the note, 300 Hz to 6 kHz) that brings the first 0.3 s's brightness to
    the target, found by halving; at most 9 dB either way."""
    f = min(max(4 * P.hz(n), 300.0), 6000.0)
    seg = y[:int(0.3 * sr)]
    lo, hi = -9.0, 9.0
    for _ in range(20):
        mid = (lo + hi) / 2
        c = P.centroid(shelf(seg, sr, f, mid), sr, 0, len(seg))
        if c < target:
            lo = mid
        else:
            hi = mid
    g = (lo + hi) / 2
    return shelf(y, sr, f, g), g

# Sounds in a recording's ring that aren't the piano's, found by tailcheck.py (seconds after the
# onset): a low thump is filtered out under the note for 0.6 s around it; a broadband burst, where
# the note has nearly died, ends the recording just before it.
REPAIR = {}
# A recording replaced by its neighbour layer (same note): F#3v16 has a low thump 3.1 s in, 27 dB
# over the band under the note, which no filter takes out without the note; F#3v15 is clean.
SUBST = {}
SUBST_ORIGINAL = {(54, 16): 15}
REPAIR_ORIGINAL = {
    (108, 9): [('cut', 2.50)],       # C8v9: a broadband burst 2.5 s in
    (105, 16): [('cut', 2.43)],      # A7v16: a burst 2.4 s in
    (81, 4): [('cut', 4.93)],        # A5v4: a burst 4.9 s in
    (30, 1): [('cut', 9.39)],        # F#1v1: a burst 9.4 s in
}

def repair(y, sr, n, fixes):
    from scipy.signal import butter, sosfilt
    y = y.copy()
    for kind, t in fixes:
        i = int(t * sr)
        if kind == 'thump':
            fc = min(0.75 * P.hz(n), 150.0)
            sos = butter(4, fc / (sr / 2), btype='highpass', output='sos')
            a, b = max(0, i - int(0.3 * sr)), min(len(y), i + int(0.3 * sr))
            f = sosfilt(sos, y, axis=0)
            w = np.zeros(len(y))
            x = int(0.05 * sr)
            w[a:b] = 1.0
            w[a:a + x] = np.linspace(0, 1, x)
            w[b - x:b] = np.linspace(1, 0, x)
            y = y * (1 - w[:, None]) + f * w[:, None]
        elif kind == 'cut':
            end = max(int(0.2 * sr), i - int(0.05 * sr))
            y = y[:end].copy()
            fade = min(int(0.4 * sr), end // 3)
            y[-fade:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, fade)))[:, None]
    return y

def ring_lowcut(y, sr, n):
    """After the strike (from 0.3 s, crossfaded over 0.1 s), a string's ring has nothing under its
    fundamental: cut there what the room adds (steps, knocks, rumble), under 0.7 x the fundamental,
    20 to 400 Hz, steeply and with no phase shift (a 4th-order Butterworth run both ways: the
    fundamental loses 0.25 dB). The strike itself keeps its knock."""
    from scipy.signal import butter, sosfiltfilt
    fc = min(max(0.7 * P.hz(n), 20.0), 400.0)
    sos = butter(4, fc / (sr / 2), btype='highpass', output='sos')
    f = sosfiltfilt(sos, y, axis=0)
    a, b = int(0.3 * sr), int(0.4 * sr)
    if len(y) <= b:
        return y
    w = np.zeros(len(y))
    w[a:b] = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, b - a))
    w[b:] = 1.0
    return y * (1 - w[:, None]) + f * w[:, None]

# Overtones restored (from partials.py --apply-list): (note, layer) -> [[partial, Hz, dB]].
RESTORE = {}

def peak(x, sr, f, g_db, q=15.0):
    """RBJ peaking EQ: a narrow boost of g_db at f."""
    from scipy.signal import lfilter
    A = 10 ** (g_db / 40)
    w = 2 * math.pi * f / sr
    al = math.sin(w) / (2 * q)
    b = [1 + al * A, -2 * math.cos(w), 1 - al * A]
    a = [1 + al / A, -2 * math.cos(w), 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)

def trim(x, sr):
    on, first, nz = P.onset(x, sr)
    s = max(0, on - int(PRE_MS * sr / 1000))
    y = x[s:].copy()
    n = max(1, int(FADE_IN_MS * sr / 1000))
    y[:n] *= (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n)))[:, None]
    return y, s, on - s

def cut_tail(y, sr, note, floor):
    """Cut where the 50 ms level falls 60 dB under its loudest, or within 6 dB of the noise floor,
    or at cap_s(note); fade out (100 ms at a natural end, the last quarter up to 2.5 s at a cap)."""
    e = P.env(y.mean(axis=1), sr, 0.05)
    top = e.max()
    ip = int(np.argmax(e))
    th = max(top * 10 ** (-60 / 20), floor * 2.0)
    below = np.where(e[ip:] < th)[0]
    end = ip + int(below[0]) if len(below) else len(y)
    cap = int(cap_s(note) * sr)
    if end > cap:
        end = cap
        fade = min(int(2.5 * sr), end // 4)
    else:
        fade = min(int(0.1 * sr), end // 4)
    y = y[:end].copy()
    y[-fade:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, fade)))[:, None]
    return y, end / sr, fade / sr

def attack(job):
    n, v = job
    fn = f"{P.name(n)}v{SUBST.get((n, v), v)}.{EXT}"
    x, sr = P.read(os.path.join(SRC, fn))
    assert sr == SR, fn
    x = highpass(x, sr, hp_hz(n))
    floor = P.noise_floor(x, sr)
    y, s, lead = trim(x, sr)
    for k, fk, g in RESTORE.get((n, v), []):
        y = peak(y, sr, fk, g)
    y = ring_lowcut(y, sr, n)
    if (n, v) in REPAIR:
        y = repair(y, sr, n, REPAIR[(n, v)])
    tone_db = 0.0
    if (n, v) in TONE:
        y, tone_db = match_tone(y, sr, n, TONE[(n, v)])
    lufs = P.loudness(y, sr, 0, int(0.4 * sr))
    y, secs, fade = cut_tail(y, sr, n, floor)
    # the pitch of what plays: the recording as cut (a short soft top note ends inside the window)
    st, ln = P.pitch_window(n, sr)
    r = P.pitch_fit(y, sr, n, st, min(ln, len(y) - st))
    c = P.cents(r['f1'], P.hz(n)) if r else None
    gain_db = REF_LUFS + treble_db(n) - lufs
    y = y * 10 ** (gain_db / 20)
    return dict(note=n, layer=v, src=fn, y=y, lufs=lufs, gain_db=gain_db, cents=c, tone_db=tone_db,
                B=r['B'] if r else None, secs=secs, fade=fade, cut_s=s / sr,
                floor_db=P.db(floor) + gain_db)

def release(k):
    fn = f"rel{k - 20}.{EXT}"
    x, sr = P.read(os.path.join(SRC, fn))
    x = highpass(x, sr, 20.0)
    y, s, lead = trim(x, sr)
    lufs = P.loudness(y, sr, 0, min(len(y), int(0.3 * sr)))
    y = y[:int(0.40 * sr)].copy()
    f = int(0.06 * sr)
    y[-f:] *= (0.5 + 0.5 * np.cos(np.linspace(0, math.pi, f)))[:, None]
    gain_db = REF_LUFS - lufs
    return dict(key=k, src=fn, y=y * 10 ** (gain_db / 20), lufs=lufs, gain_db=gain_db)

def layer_offsets():
    """Each layer's level (dB, from the loudest at velocity 1) so that, with the Sampler's velocity
    at 1 (level x velocity inside a layer), the level follows CURVE * log10(v) as closely as it can:
    the mean gap over the layer's velocities is 0."""
    out = []
    for lo, hi in VEL:
        vs = np.arange(max(lo, 12), hi + 1) / 127
        out.append(float(np.mean(CURVE * np.log10(vs) - 20 * np.log10(vs))))
    return out

def main():
    if os.environ.get('RESTORE'):
        for key, fx in json.load(open(os.environ['RESTORE'])).items():
            n_, v_ = map(int, key.split(','))
            RESTORE[(n_, v_)] = fx
    if os.environ.get('SOURCE', 'original') == 'original':
        REPAIR.update(REPAIR_ORIGINAL)
        SUBST.update(SUBST_ORIGINAL)
    jobs = [(n, v) for n in NOTES for v in LAYERS]
    with Pool(16) as pool:
        bright = dict(pool.map(brightness, jobs, chunksize=2))
    if os.environ.get('TONE_FIX') == '1':
        TONE.update(tone_targets(bright))
    print('tone matched:', ', '.join(f"{P.name(n)} v{v} ({1200 * math.log2(bright[(n, v)] / t):+.0f} c)" for (n, v), t in sorted(TONE.items())))
    with Pool(16) as pool:
        recs = pool.map(attack, jobs, chunksize=2)
        rels = pool.map(release, range(21, 109), chunksize=4)
    # C8's four softest layers have no pitch the fit can read: they take the other layers' median
    by_note = {}
    for r in recs:
        by_note.setdefault(r['note'], []).append(r)
    for n, rs in by_note.items():
        known = [r['cents'] for r in rs if r['cents'] is not None]
        for r in rs:
            if r['cents'] is None:
                r['cents'] = float(np.median(known))
                r['cents_from'] = 'median of the note'
    # one gain for every file, so the loudest peak is -1 dBFS (16-bit keeps the soft ones fine:
    # each file's own noise sits far above 16-bit's)
    top = max(np.abs(r['y']).max() for r in recs + rels)
    g_all = 10 ** (-1 / 20) / top
    off = layer_offsets()
    sdir = os.path.join(PACK, 'samples', ID)
    shutil.rmtree(sdir, ignore_errors=True)
    os.makedirs(sdir)
    os.makedirs(os.path.join(PACK, 'instruments'), exist_ok=True)
    regions = []
    for i, v in enumerate(LAYERS):
        lo, hi = VEL[i]
        for n in NOTES:
            r = next(q for q in recs if q['note'] == n and q['layer'] == v)
            fname = f"{P.name(n).replace('#', 's')}-v{v:02d}.flac"
            sf.write(os.path.join(sdir, fname), r['y'] * g_all, SR, subtype='PCM_16', format='FLAC')
            klo, khi = max(21, n - 1), min(108, n + 1)
            regions.append(dict(file=f"samples/{ID}/{fname}", root=n, keys=[klo, khi], velocity=[lo, hi],
                                tune=round(-r['cents'], 1), volume=round(off[i], 2)))
            r['file'] = fname
    REL_DB = -34.0
    for r in rels:
        fname = f"key-up-{P.name(r['key']).replace('#', 's')}.flac"
        sf.write(os.path.join(sdir, fname), r['y'] * g_all, SR, subtype='PCM_16', format='FLAC')
        regions.append(dict(file=f"samples/{ID}/{fname}", root=r['key'], keys=[r['key'], r['key']],
                            velocity=[1, 127], trigger='release', volume=REL_DB))
        r['file'] = fname
    meta = dict(layers=LAYERS, vel=VEL, curve=CURVE, offsets=off, g_all_db=P.db(g_all), rel_db=REL_DB,
                recs=[{k: q[k] for k in q if k != 'y'} for q in recs],
                rels=[{k: q[k] for k in q if k != 'y'} for q in rels])
    json.dump(meta, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meas', 'build.json'), 'w'), indent=1)
    write_toml(regions)
    print(f"{len(recs)} attack recordings, {len(rels)} key-up sounds; all {P.db(g_all):+.1f} dB; offsets "
          + ', '.join(f"v{v}: {o:+.1f}" for v, o in zip(LAYERS, off)))

HEAD = '''# Made for music2 from the Salamander Grand Piano V3 (Alexander Holm, CC-BY 3.0), by
# tools/piano/build.py in https://github.com/BreadBowlAI/music2-packs: 8 of its 16 velocity layers, every
# recording evened in loudness across the keys and tuned to equal temperament (within 5 cents).
# velocity = 1: inside a layer the level follows the velocity; the layers' own volumes make the
# whole curve about 32 x log10(velocity) dB, so velocity 0.5 is about 10 dB under 1.0.
# release: the dampers stop a note in about {release} s once the key is up; the key's own
# sound as it comes up (Salamander's hammer noise) plays then, 34 dB under.
# level: as loud as @m2/classic-keys' upright: a note at velocity 0.85 peaks near -12.5 dBFS (the
# top keys up to -8), a 7-note chord at 0.8 near -4.5 dBFS, a 10-note one near -2; a short phrase
# plays near -23 LUFS.
label = "Grand Piano"
category = "Keys"
description = "A Yamaha C5 grand piano, recorded: eight loudness layers from a soft, round touch to a bright, ringing one, with the key's own sound as you let go"
tags = ["piano", "grand", "acoustic", "keys"]
engine = "std:sampler"
mode = "gate"
level = {level}
release = {release}
velocity = 1
voices = 48
turns = "key"
'''

def write_toml(regions, level=-2.0, release=0.35):
    lv = os.environ.get('LEVEL')
    if lv is not None:
        level = float(lv)
    out = [HEAD.format(level=f"{level:g}", release=f"{release:g}")]
    for r in regions:
        out.append('[[region]]')
        out.append(f'file = "{r["file"]}"')
        out.append(f'root = {r["root"]}')
        out.append(f'keys = [{r["keys"][0]}, {r["keys"][1]}]')
        out.append(f'velocity = [{r["velocity"][0]}, {r["velocity"][1]}]')
        if r.get('trigger'):
            out.append(f'trigger = "{r["trigger"]}"')
        if r.get('tune'):
            out.append(f'tune = {r["tune"]:g}')
        if r.get('volume'):
            out.append(f'volume = {r["volume"]:g}')
        out.append('')
    open(os.path.join(PACK, 'instruments', f'{ID}.toml'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    main()
