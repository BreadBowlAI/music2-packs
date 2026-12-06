"""Build the instruments of @m2/mallets from their recordings, one SFZ each, as the first round did:

  1. each recording: find its start (a short fade in, so none clicks), cut its tail where it has faded 60 dB or
     reached its noise (faded out; at most `cap` seconds), measure its pitch and its loudness;
  2. the instrument: each layer's keys (every key plays its nearest recording; a tie goes to the higher one,
     played down), its velocities, a `tune` for every recording more than 1.5 cents off, a `volume` that evens
     the notes of a layer (halfway to the layer's median, at most 6 dB) and keeps the layers 3 to 5 dB apart;
  3. every file 16-bit (TPDF dither) at its own sample rate, made as loud as 16 bits allow (peak -1 dBFS), its
     region's `volume` giving its level back;
  4. the SFZ, `m2 pack import-sfz`, then the instrument put into the pack with what the import can't know
     (description, tags, mode, release, velocity, voices; its level comes from levels.py).

    python -I build.py [id ...]          (none: every instrument of specs_mallets.py)

Writes stage/<id>/ (SFZ, samples, <id>.json with every measurement), imported/<id>/, and
packs/mallets/{instruments/<id>.toml, samples/<id>/}.
"""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

WORK = os.path.dirname(HERE)
STAGE = os.path.join(WORK, 'stage')
IMPORTED = os.path.join(WORK, 'imported')
PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'
M2 = os.environ.get('M2', '/home/jerry/m2-runs/instruments/inst2/bin/m2')

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def mname(m):
    return f'{NAMES[m % 12]}{m // 12 - 1}'


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def db(v):
    return 20 * math.log10(max(v, 1e-12))


# --- measuring and preparing one recording ------------------------------------------------------------

def env(x, sr, win=0.03, hop=0.01):
    """RMS envelope of the channels' mean, one value per `hop`."""
    m = x.mean(axis=1)
    h, w = max(1, int(hop * sr)), max(1, int(win * sr))
    c = np.concatenate([[0.0], np.cumsum(m * m)])
    idx = np.arange(0, max(1, len(m) - w + 1), h)
    return np.sqrt(np.maximum((c[idx + w] - c[idx]) / w, 0)), h


def k_filter(sr):
    """ITU-R BS.1770 K-weighting: a high shelf, then a high pass."""
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / sr)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / sr)
    a2 = [1, 2 * (K * K - 1) / (1 + K / Q + K * K), (1 - K / Q + K * K) / (1 + K / Q + K * K)]
    return (b1, a1), ([1, -2, 1], a2)


def loudness(x, sr, window=0.2):
    """A struck note's loudness: its loudest momentary loudness (K-weighted, `window` seconds), in LUFS. 200 ms,
    as the ear hears a short note (the orch track's measure)."""
    (b1, a1), (b2, a2) = k_filter(sr)
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    p = (y ** 2).sum(axis=1)
    w, h = int(window * sr), int(0.01 * sr)
    if len(p) < w:
        p = np.concatenate([p, np.zeros(w - len(p))])
    c = np.concatenate([[0.0], np.cumsum(p)])
    idx = np.arange(0, len(p) - w + 1, h)
    return float(-0.691 + 10 * np.log10(((c[idx + w] - c[idx]) / w).max() + 1e-20))


def peak_near(seg, sr, f, cents=70):
    """The strongest spectral peak within `cents` of f (Hann window, zero-padded, parabolic): its Hz."""
    n = len(seg)
    nfft = 1 << int(math.ceil(math.log2(max(n, 4096) * 4)))
    X = np.abs(np.fft.rfft((seg - seg.mean()) * np.hanning(n), nfft)) + 1e-20
    df = sr / nfft
    lo, hi = int(f * 2 ** (-cents / 1200) / df), int(f * 2 ** (cents / 1200) / df) + 1
    if lo < 2 or hi >= len(X) - 1:
        return None
    k = lo + int(np.argmax(X[lo:hi]))
    if k in (lo, hi - 1):
        return None  # the strongest is at the window's edge: no peak here
    a, b, c = np.log(X[k - 1]), np.log(X[k]), np.log(X[k + 1])
    d = a - 2 * b + c
    return (k + (0.5 * (a - c) / d if d else 0.0)) * df


def pitch_of(y, sr, onset, note, how):
    """Cents from `note`: the fundamental ('fund': bars, plates and pans, whose overtones aren't whole multiples),
    or a tubular bell's 4th mode, an octave above the strike note we hear ('chime')."""
    if how is None:
        return None
    a = onset + int(0.05 * sr)
    L = int(min(1.0, max(0.35, 60 / hz(note))) * sr)
    seg = y[a:a + L].mean(axis=1)
    if len(seg) < 2048:
        seg = y[onset:onset + L].mean(axis=1)
    f = peak_near(seg, sr, hz(note + 12) if how == 'chime' else hz(note))
    if not f:
        return None
    if how == 'chime':
        f /= 2
    return 1200 * math.log2(f / hz(note))


def cos_in(n):
    return 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n))


def prep(job):
    """One recording: read, start, end, pitch, loudness. Returns its measurements and audio (float32)."""
    rec, p = job
    x, sr = sf.read(rec['src'], dtype='float64', always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    x = x[:, :2]
    a = np.abs(x).max(axis=1)
    pk = float(a.max())
    out = dict(rec, sr=sr, src_frames=len(x), src_peak_db=round(db(pk), 2))
    e, h = env(x, sr)
    live = e[e > 1e-7]
    floor = float(np.percentile(live, 2)) if len(live) else 1e-7
    out['floor_db'] = round(db(floor), 1)
    # the start: the first sample 40 dB under the peak, walked back to where the sound rises out of the noise
    i = int(np.argmax(a > pk * 10 ** (-40 / 20)))
    lo = max(pk * 10 ** (-66 / 20), floor * 2)
    j, limit = i, max(0, i - int(0.02 * sr))
    while j > limit and a[j] > lo:
        j -= 1
    start = max(0, j - int(p['pre_ms'] / 1000 * sr))
    y = x[start:].copy()
    on = i - start
    # a short fade in: over the quiet lead (at most 2 ms), or 0.5 ms when the file starts on the sound
    n_in = max(int(0.0005 * sr), min(on, int(0.002 * sr)))
    y[:n_in] *= cos_in(n_in)[:, None]
    out['first_db'] = round(db(abs(x[start]).max() / pk), 1)
    out['start_ms'] = round(1000 * start / sr, 1)
    # the end: the last 30 ms block above max(peak - tail_db, noise + 6 dB), plus 30 ms; at most `cap` seconds
    e, h = env(y, sr)
    top = e.max()
    thr = max(top * 10 ** (-p['tail_db'] / 20), floor * 2)
    above = np.nonzero(e > thr)[0]
    end = min(len(y), (int(above[-1]) + 1) * h + int(0.03 * sr)) if len(above) else len(y)
    capped = end > int(p['cap'] * sr)
    if capped:
        end = int(p['cap'] * sr)
    y = y[:end]
    n_out = min(len(y), int((p['cap_fade'] if capped else p['fade_out']) * sr))
    y[-n_out:] *= cos_in(n_out)[::-1][:, None]
    out['seconds'] = round(len(y) / sr, 3)
    out['capped'] = capped
    out['natural_end_s'] = round((int(above[-1]) + 1) * h / sr, 2) if len(above) else None
    dc = float(y.mean())
    out['dc'] = round(dc / pk, 5)
    out['cents'] = None if rec.get('trigger') == 'release' else pitch_of(y, sr, on, rec['note'], p['pitch'])
    if out['cents'] is not None:
        out['cents'] = round(out['cents'], 1)
    out['loudness'] = round(loudness(y, sr), 2)
    out['peak_db'] = round(db(float(np.abs(y).max())), 2)
    out['audio'] = y.astype(np.float32)
    return out


def write16(path, y, sr):
    """16-bit WAV with TPDF dither (seeded by the file's name, so a rebuild writes the same bytes)."""
    rng = np.random.default_rng(int(hashlib.sha256(os.path.basename(path).encode()).hexdigest()[:8], 16))
    d = rng.random(y.shape) - rng.random(y.shape)
    z = np.clip(np.round(y.astype(np.float64) * 32767.0 + d), -32768, 32767).astype(np.int16)
    sf.write(path, z, sr, subtype='PCM_16')


# --- planning the instrument --------------------------------------------------------------------------

def vel_ranges(n, splits=None):
    """n velocity layers as [lo, hi]: `splits` are each layer's highest velocity but the last's; else even."""
    if splits:
        b = [0] + list(splits) + [127]
        return [(b[i] + 1, b[i + 1]) for i in range(n)]
    edges = [round(i * 127 / n) for i in range(n + 1)]
    return [(edges[i] + 1, edges[i + 1]) for i in range(n)]


def key_map(roots, lo, hi):
    """Each key from lo to hi to its nearest root (a tie goes to the higher root: played down sounds better)."""
    out = {}
    for k in range(lo, hi + 1):
        r = min(roots, key=lambda r: (abs(r - k), -r))
        out.setdefault(r, []).append(k)
    return {r: (min(ks), max(ks)) for r, ks in out.items()}


def lv_of(att, r):
    """The mean loudness of r's takes (its layer and note)."""
    return float(np.mean([q['loudness'] for q in att if q['L'] == r['L'] and q['note'] == r['note']]))


def plan(spec, recs):
    """Regions for the SFZ and a report. Fills each recording's tune and volume."""
    rep = {'warnings': []}
    att = [r for r in recs if r.get('trigger', 'attack') == 'attack']
    rel = [r for r in recs if r.get('trigger') == 'release']
    nl = len(spec['layers'])
    # tune: every recording more than 1.5 cents off, back to its note
    for r in att:
        c = r['cents']
        if c is None:
            rep['warnings'].append(f"{os.path.basename(r['src'])}: no pitch found, played as recorded")
            r['tune'] = 0
        elif abs(c) > 45:
            rep['warnings'].append(f"{os.path.basename(r['src'])}: {c:+.0f} cents from {mname(r['note'])}: too far to "
                                   "trust, played as recorded")
            r['tune'] = 0
        else:
            r['tune'] = -int(round(c)) if abs(c) > 1.5 else 0
    # levels: each note of a layer halfway to the layer's median loudness (at most 6 dB), the layers 3 to 5 dB
    # apart (the louder layer louder), near the grand piano's 4 to 5.5 dB (the orch track kept 3 to 6)
    # takes of one note and layer as loud as each other (their mean): one player's same stroke
    for r in att:
        r['take_db'] = max(-6.0, min(6.0, lv_of(att, r) - r['loudness']))
    corr, med = {}, []
    for L in range(nl):
        notes = sorted({r['note'] for r in att if r['L'] == L})
        lv = {n: float(np.mean([r['loudness'] for r in att if r['L'] == L and r['note'] == n])) for n in notes}
        m = float(np.median(list(lv.values())))
        for n in notes:
            corr[(L, n)] = max(-6.0, min(6.0, 0.5 * (m - lv[n])))
        med.append(float(np.median([r['loudness'] + r['take_db'] + corr[(L, r['note'])] for r in att if r['L'] == L])))
    gmin, gmax = spec.get('layer_gap', (3.0, 5.0))
    new = list(med)
    for L in range(nl - 2, -1, -1):
        new[L] = new[L + 1] - min(max(med[L + 1] - med[L], gmin), gmax)
    off = [new[L] - med[L] for L in range(nl)]
    rep['layer_loudness'] = [round(v, 1) for v in med]
    rep['layer_offset_db'] = [round(v, 1) for v in off]
    # base: the top layer's median recording peaks at -6 dBFS at full velocity (levels.py then sets the level)
    tops = [r['peak_db'] + r['take_db'] + corr[(r['L'], r['note'])] + off[r['L']] for r in att if r['L'] == nl - 1]
    base = -6.0 - float(np.median(tops))
    for r in att:
        r['norm_db'] = -1.0 - r['peak_db']
        r['volume'] = round(-r['norm_db'] + r['take_db'] + corr[(r['L'], r['note'])] + off[r['L']] + base, 2)
    # release sounds: `release_db` under the instrument's median note
    if rel:
        typical = float(np.median([r['peak_db'] + r['take_db'] + corr[(r['L'], r['note'])] + off[r['L']] + base for r in att]))
        for r in rel:
            r['norm_db'] = -1.0 - r['peak_db']
            r['volume'] = round(typical + spec['release_db'] - (-1.0), 2)
            r['tune'] = 0
    # regions
    lo, hi = spec['keys']
    vr = vel_ranges(nl, spec.get('vel_splits'))
    regions = []
    stretch = 0
    for L in range(nl):
        lay = [r for r in att if r['L'] == L]
        roots = sorted({r['note'] for r in lay})
        km = key_map(roots, lo, hi)
        for n in roots:
            if n not in km:
                continue  # a note the layer's neighbours cover (outside the range)
            k0, k1 = km[n]
            stretch = max(stretch, n - k0, k1 - n)
            takes = sorted([r for r in lay if r['note'] == n], key=lambda r: r['take'])
            for t, r in enumerate(takes):
                regions.append(dict(sample=r['out'], lokey=k0, hikey=k1, key=n, lovel=vr[L][0], hivel=vr[L][1],
                                    tune=r['tune'], volume=r['volume'],
                                    seq=(t + 1, len(takes)) if len(takes) > 1 else None))
    for r in rel:
        for k in range(lo, hi + 1):
            regions.append(dict(sample=r['out'], lokey=k, hikey=k, key=k, lovel=1, hivel=127, tune=0,
                                volume=r['volume'], seq=None, trigger='release'))
    rep['max_stretch'] = stretch
    rep['range'] = [mname(lo), mname(hi)]
    rep['velocity_ranges'] = vr
    return regions, rep


def write_sfz(path, spec, regions):
    lines = [f"// {spec['label']}: {spec['description']}."]
    lines += [f'// {l}' for l in spec['credit']]
    lines += ['// Prepared for music2 by tools/build.py: trimmed, faded, pitch measured and tuned, levels evened, 16-bit.',
              '', '<global>', 'ampeg_attack=0', f"amp_veltrack={int(round(spec['velocity'] * 100))}"]
    if spec['mode'] == 'gate':
        lines.append(f"ampeg_release={spec['release']}")
    for r in regions:
        op = [f"sample={r['sample']}", f"lokey={r['lokey']}", f"hikey={r['hikey']}", f"pitch_keycenter={r['key']}",
              f"lovel={r['lovel']}", f"hivel={r['hivel']}"]
        if r.get('trigger') == 'release':
            op.append('trigger=release')
        elif spec['mode'] == 'oneshot':
            op.append('loop_mode=one_shot')
        if r['tune']:
            op.append(f"tune={r['tune']}")
        op.append(f"volume={r['volume']}")
        if r['seq']:
            op += [f"seq_length={r['seq'][1]}", f"seq_position={r['seq'][0]}"]
        lines.append('<region> ' + ' '.join(op))
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')


# --- one instrument -----------------------------------------------------------------------------------

PREP_KEYS = ('pre_ms', 'tail_db', 'cap', 'cap_fade', 'fade_out', 'pitch')


def build(spec, jobs=16):
    iid = spec['id']
    recs = spec['collect']()
    layers = spec['layers']
    for r in recs:
        r.setdefault('trigger', 'attack')
        if r['trigger'] == 'attack':
            r['note'] = r['named'] + spec.get('shift', 0)
            r['L'] = layers.index(r['layer'])
        else:
            r['note'] = r['named']
            r['L'] = -1
    p = {k: spec.get(k, d) for k, d in zip(PREP_KEYS, (2.0, 60.0, 6.0, 1.0, 0.1, 'fund'))}
    # each recording once, however many regions play it (the pan's upper octave plays its third layer twice)
    uniq = {}
    for r in recs:
        uniq.setdefault(r['src'], r)
    with Pool(jobs) as pool:
        prepared = {q['src']: q for q in pool.map(prep, [(r, p) for r in uniq.values()], chunksize=1)}
    mt = spec.get('max_takes')
    if mt:
        # of each layer's note, the `mt` takes nearest the takes' median loudness: the most alike, so they play in
        # turn without one sticking out (a weak hit is left out)
        keep = []
        for key in sorted({(r['L'], r['note'], r['trigger']) for r in recs}):
            rs = [r for r in recs if (r['L'], r['note'], r['trigger']) == key]
            med = float(np.median([prepared[r['src']]['loudness'] for r in rs]))
            rs = sorted(rs, key=lambda r: (abs(prepared[r['src']]['loudness'] - med), r['take']))[:mt]
            for i, r in enumerate(sorted(rs, key=lambda r: r['take'])):
                r['take'] = i + 1
            keep += rs
        recs = keep
        used = {r['src'] for r in recs}
        prepared = {k: q for k, q in prepared.items() if k in used}
        for r in recs:  # a file two layers share takes its name from the first
            prepared[r['src']].setdefault('named_take', (r['L'], r['take']))
        for q in prepared.values():
            q['L'], q['take'] = q.pop('named_take')
    d = os.path.join(STAGE, iid)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, 'samples', iid))
    for q in prepared.values():
        stem = (f"{iid}-{mname(q['note'])}-v{q['L'] + 1}-{q['take']}" if q['trigger'] == 'attack'
                else f"{iid}-{q['name']}")
        q['out'] = f"samples/{iid}/{stem.replace('#', 's')}.wav"
    done = []
    for r in recs:
        q = prepared[r['src']]
        done.append(dict({k: v for k, v in q.items() if k != 'audio'}, **{k: r[k] for k in ('layer', 'L', 'take')}))
    regions, rep = plan(spec, done)
    nbytes = nsamp = 0
    for q in prepared.values():
        y = q.pop('audio')
        path = os.path.join(d, q['out'])
        write16(path, y * 10 ** ((-1.0 - q['peak_db']) / 20), q['sr'])
        nbytes += os.path.getsize(path)
        nsamp += y.shape[0] * y.shape[1]
    write_sfz(os.path.join(d, f'{iid}.sfz'), spec, regions)
    att = [r for r in done if r['trigger'] == 'attack']
    cs = [r['cents'] for r in att if r['cents'] is not None]
    rep.update(id=iid, files=len(prepared), regions=len(regions), disk_mb=round(nbytes / 1e6, 1),
               memory_mb=round(nsamp * 4 / 1e6, 1), notes=len({r['note'] for r in att}), layers=len(layers),
               takes=max(sum(1 for q in att if (q['L'], q['note']) == (r['L'], r['note'])) for r in att),
               cents_median=round(float(np.median(cs)), 1) if cs else None,
               cents_worst=max(cs, key=abs) if cs else None,
               capped=sum(1 for q in prepared.values() if q['capped']),
               recordings=done)
    with open(os.path.join(d, f'{iid}.json'), 'w') as f:
        json.dump(rep, f, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
    print(f"{iid:14s} files {len(prepared):3d} regions {len(regions):4d} notes {rep['notes']:2d} layers {len(layers)} "
          f"takes<={rep['takes']} disk {rep['disk_mb']:5.1f} MB memory {rep['memory_mb']:6.1f} MB stretch {rep['max_stretch']} "
          f"cents median {rep['cents_median']} worst {rep['cents_worst']} capped {rep['capped']} "
          f"layers {rep['layer_loudness']} LUFS offsets {rep['layer_offset_db']} dB", flush=True)
    for w in rep['warnings']:
        print('   !', w)
    imp = os.path.join(IMPORTED, iid)
    shutil.rmtree(imp, ignore_errors=True)
    os.makedirs(IMPORTED, exist_ok=True)
    res = subprocess.run([M2, 'pack', 'import-sfz', os.path.join(d, f'{iid}.sfz'), imp, '--name', f'@m2/{iid}',
                          '--label', spec['label'], '--category', spec.get('category', 'Mallets'), '--license', 'CC0-1.0'],
                         capture_output=True, text=True)
    said = (res.stdout + res.stderr).strip()
    if res.returncode:
        raise SystemExit(f'{iid}: the import failed:\n{said}')
    rep['import'] = [l for l in said.splitlines() if l.startswith(('changed', 'left out', 'ignored'))]
    with open(os.path.join(d, f'{iid}.json'), 'w') as f:
        json.dump(rep, f, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
    for l in rep['import']:
        print('   import:', l)
    install(spec, imp)


def install(spec, imp):
    """The imported instrument into the pack: its samples, and its toml with the settings set by hand."""
    iid = spec['id']
    dest = os.path.join(PACKS, spec['pack'])
    os.makedirs(os.path.join(dest, 'instruments'), exist_ok=True)
    shutil.rmtree(os.path.join(dest, 'samples', iid), ignore_errors=True)
    shutil.copytree(os.path.join(imp, 'samples', iid), os.path.join(dest, 'samples', iid))
    src = open(os.path.join(imp, 'instruments', f'{iid}.toml')).read()
    head, body = src.split('[[region]]', 1)
    kv = {}
    for line in head.splitlines():
        if line.strip() and not line.startswith('#'):
            k, v = line.split('=', 1)
            kv[k.strip()] = v.strip()
    kv['description'] = json.dumps(spec['description'])
    kv['tags'] = '[' + ', '.join(json.dumps(t) for t in spec['tags']) + ']'
    kv['mode'] = json.dumps(spec['mode'])
    if spec['mode'] == 'gate':
        kv['release'] = f"{spec['release']:g}"
    else:
        kv.pop('release', None)
    kv['velocity'] = f"{spec['velocity']:g}"
    kv['voices'] = str(spec['voices'])
    lv = os.path.join(HERE, 'levels.json')
    levels = json.load(open(lv)) if os.path.exists(lv) else {}
    kv['level'] = f"{levels.get(iid, 0.0):g}"
    order = ['label', 'category', 'description', 'tags', 'engine', 'mode', 'tune', 'level', 'attack', 'release',
             'velocity', 'voices', 'turns']
    out = [f"# Made by `m2 pack import-sfz` from {iid}.sfz, which tools/build.py wrote from the recordings (see the README)."]
    out += ['# ' + l for l in spec['why'].splitlines()]
    out.append('# level: so the demo phrase plays at about -22 LUFS with peaks under -3 dBFS, as the other recorded packs (levels.py).')
    for k in order + [k for k in kv if k not in order]:
        if k in kv:
            out.append(f'{k} = {kv.pop(k)}')
    with open(os.path.join(dest, 'instruments', f'{iid}.toml'), 'w') as f:
        f.write('\n'.join(out) + '\n\n[[region]]' + body)


if __name__ == '__main__':
    import specs_mallets as S
    which = sys.argv[1:]
    for spec in S.INSTRUMENTS:
        if not which or spec['id'] in which:
            build(spec)
