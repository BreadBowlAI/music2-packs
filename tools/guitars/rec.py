"""Build one recorded instrument of the second round (guitars, basses, sitar): read its recordings, measure
their pitch, trim them (clean starts, tails cut where they fall quiet, faded), even their levels across the
keyboard and between layers, write 16-bit WAVs and an SFZ, import the SFZ with `m2 pack import-sfz`, and put
the instrument into its pack, with what the import can't know set by hand.

    python -I rec.py <specs module> <instrument id | all>

A spec (a dict in the specs module's INSTRUMENTS) says:
  id, pack, label, category, description, tags        the instrument
  collect() -> recordings                             dicts: src, note (sounding), layer (1 softest), rr, trigger
  layers {layer: (lo, hi)}                            velocity ranges
  mono                                                mix to one channel (the stereo is near mono)
  trim dict(pre_ms, lead_db, fade_in_ms, tail_db, max_s (number or fn(note)), fade_frac, fade_min, fade_max)
  pad_ms                                              digital silence before each recording, skipped by `offset`
  ext (below, above)                                  semitones the lowest and highest notes reach past themselves
  pitch dict(start, seg)                              where each note's pitch is measured (s after the onset)
  tune_over                                           retune when further off than this (cents)
  level dict(vt, steps, keyboard_db, clip_db)         velocity (veltrack) and the loudness steps between layers
  release dict(db, pre_ms, tail_db, takes)            release sounds: their level against the plucks
  hand dict(mode, release, voices, ...)               instrument settings
  why, credit, licence                                notes for the toml and README
"""
import importlib.util, json, math, os, re, shutil, subprocess, sys, collections
from multiprocessing import Pool
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proc, wavlib

WORK = os.path.dirname(HERE)
STAGE = os.path.join(WORK, 'stage')
IMPORTED = os.path.join(WORK, 'imported')
PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'
M2 = os.environ.get('M2', '/home/jerry/m2-runs/instruments/inst2/bin/m2')
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def nname(n):
    return f"{NAMES[n % 12]}{n // 12 - 1}"

def vt_gain_db(vt, vel):
    """The Sampler's velocity part of the level, in dB, at MIDI velocity `vel`: 1 - vt + vt * vel / 127."""
    return 20 * math.log10(max(1 - vt + vt * vel / 127, 1e-6))

# ---------------------------------------------------------------- one recording

def process(job):
    r, spec = job
    t = dict(pre_ms=2.0, lead_db=-45.0, fade_in_ms=1.5, tail_db=-45.0, max_s=6.0, fade_frac=0.25, fade_min=0.15,
             fade_max=1.5, abrupt_db=-60.0)
    t.update(spec.get('trim', {}))
    if r['trigger'] == 'release':
        t.update(spec.get('release', {}).get('trim', {}))
    x, sr = proc.read(r['src'])
    if spec.get('mono') and x.shape[1] > 1:
        x = x.mean(axis=1, keepdims=True)
    fixed = []
    if spec.get('declick', True):
        x, fixed = proc.declick(x.copy(), sr)
        x, more = proc.declick_steps(x, sr)
        fixed = sorted(set(fixed + more))
    if r.get('darken'):
        x = darken(x, sr, r['note'], r['darken'])
    out = dict(r, sr=sr, declicked=fixed)
    # a note starts at its attack (a pick's scrape before it left out, so it plays on time); a release sound at its onset
    o = proc.attack_start(x, sr, lead_ms=t.get('lead_ms', 8.0)) if r['trigger'] == 'attack' else proc.onset(x, sr, t['lead_db'])
    # pitch, on the recording as it is
    if r['trigger'] == 'attack' and spec.get('pitched', True):
        ps = spec.get('pitch', {})
        f0 = wavlib.hz(r['note'])
        c, spread = wavlib.note_pitch4(x, sr, f0, o / sr, ps.get('len', 0.7), ps.get('skip', 0.1), span=ps.get('span', 80))
        out['cents'], out['spread'] = c, spread
    s = max(0, o - int(t['pre_ms'] * sr / 1000))
    y = x[s:]
    y, faded = proc.clean_start(y, sr, t['fade_in_ms'], t['abrupt_db'])
    out['faded'] = faded
    end = proc.decay_end(y, sr, t['tail_db'])
    cap = t['max_s'](r['note']) if callable(t['max_s']) else t['max_s']
    end = min(len(y), end + int(0.05 * sr), int(cap * sr))
    fade = min(t['fade_max'], max(t['fade_min'], t['fade_frac'] * end / sr))
    y = proc.cut_tail(y, sr, end, fade)
    out['onset'] = o - s
    # clipped: the longest run of samples at the recording's peak, when it reaches full scale
    pk = float(np.abs(x).max())
    run = 0
    if pk >= 0.99:
        near = (np.abs(x) > pk * 0.999).any(axis=1).astype(np.int8)
        edges = np.flatnonzero(np.diff(np.concatenate([[0], near, [0]])))
        run = int((edges[1::2] - edges[::2]).max()) if len(edges) else 0
    out['clip_run'] = run
    out['loud'] = proc.loudness(y, sr, out['onset'], spec.get('level', {}).get('window', 0.4))
    out['peak'] = float(np.abs(y).max())
    out['len_s'] = len(y) / sr
    out['y'] = y.astype(np.float32)
    return out

def darken(x, sr, note, d):
    """A softer pluck from a recording that has one dynamic: a gentle low-pass (one pole, 6 dB an octave) at
    d['mult'] times the note's frequency, held between d['lo'] and d['hi'] Hz: a softly plucked string has
    less of its upper harmonics."""
    from scipy.signal import butter, lfilter
    fc = min(d.get('hi', 5000), max(d.get('lo', 1200), d.get('mult', 6) * wavlib.hz(note)))
    b, a = butter(d.get('order', 1), fc / (sr / 2))
    return lfilter(b, a, x, axis=0)

def with_soft_layer(recs, d):
    """Each recording twice: as it is (layer 2), and darkened (layer 1, darken())."""
    out = []
    for r in recs:
        out.append(dict(r, layer=2))
        out.append(dict(r, layer=1, darken=d))
    return out

# ---------------------------------------------------------------- levels

def lowess(xs, ys, x0, width):
    """Local straight-line fit of ys over xs (tricube weights within `width`), at x0."""
    d = np.abs(xs - x0)
    w = np.clip(1 - (d / width) ** 3, 0, None) ** 3
    if w.sum() < 1e-6:
        return float(np.median(ys))
    if len(set(xs[w > 0])) < 2:
        return float(np.average(ys, weights=w))
    A = np.vstack([np.ones_like(xs), xs - x0]).T
    W = np.diag(w)
    beta = np.linalg.lstsq(A.T @ W @ A, A.T @ W @ ys, rcond=None)[0]
    return float(beta[0])

def plan_levels(spec, recs):
    """The gain (dB) each attack recording gets: every note on one smooth curve across the keyboard, its
    takes alike, and each layer placed so the step between layers, where velocity crosses from one to the
    next, is a small one (lv['steps'], clamped from what the recordings have)."""
    lv = dict(vt=0.6, steps=(0.5, 2.5), width=7.0, clip_db=8.0, keyboard_flat=0.0)
    lv.update(spec.get('level', {}))
    att = [r for r in recs if r['trigger'] == 'attack']
    layers = sorted(set(r['layer'] for r in att))
    lmean = {k: float(np.median([r['loud'] for r in att if r['layer'] == k])) for k in layers}
    xs = np.array([r['note'] for r in att], float)
    resid = np.array([r['loud'] - lmean[r['layer']] for r in att])
    # robust smooth curve across the keyboard (two passes, the far-off ones weighed down)
    K = {}
    notes = sorted(set(int(n) for n in xs))
    rw = np.ones_like(resid)
    for _ in range(2):
        K = {n: lowess(xs[rw > 0.1], resid[rw > 0.1], n, lv['width']) for n in notes}
        e = resid - np.array([K[int(n)] for n in xs])
        s = np.median(np.abs(e)) * 6 + 1e-6
        rw = np.clip(1 - (e / s) ** 2, 0, None) ** 2
    # optionally flatten the curve's own trend (fraction 0..1)
    km = np.median(list(K.values()))
    K = {n: km + (v - km) * (1 - lv['keyboard_flat']) for n, v in K.items()}
    # natural steps between layers (median over notes both have)
    def at(k, n):
        rs = [r['loud'] for r in att if r['layer'] == k and r['note'] == n]
        return float(np.median(rs)) if rs else None
    steps = {}
    for a, b in zip(layers, layers[1:]):
        d = [at(b, n) - at(a, n) for n in notes if at(a, n) is not None and at(b, n) is not None]
        steps[(a, b)] = float(np.median(d)) if d else 0.0
    # place each layer: the top one stays, each lower one so its top velocity meets the next one's bottom
    # a target step below it
    V = {layers[-1]: 0.0}
    ranges = spec['layers']
    for a, b in reversed(list(zip(layers, layers[1:]))):
        tgt = min(lv['steps'][1], max(lv['steps'][0], steps[(a, b)]))
        dg = vt_gain_db(lv['vt'], ranges[b][0]) - vt_gain_db(lv['vt'], ranges[a][1])
        # level(a at its top) + tgt = level(b at its bottom):  (lmean[a] + V[a]) + tgt = (lmean[b] + V[b]) + dg
        V[a] = lmean[b] + V[b] + dg - tgt - lmean[a]
    gains = {}
    report = []
    for r in att:
        target = lmean[r['layer']] + V[r['layer']] + K[r['note']]
        g = target - r['loud']
        if abs(g - V[r['layer']]) > lv['clip_db']:
            report.append(f"{os.path.basename(r['src'])}: {g - V[r['layer']]:+.1f} dB from its layer's curve, held to ±{lv['clip_db']:g}")
            g = V[r['layer']] + math.copysign(lv['clip_db'], g - V[r['layer']])
        gains[id(r)] = g
    info = dict(layer_loud={k: round(v, 1) for k, v in lmean.items()}, natural_steps={f'{a}-{b}': round(v, 1) for (a, b), v in steps.items()},
                layer_offset={k: round(v, 1) for k, v in V.items()}, keyboard={nname(n): round(v, 1) for n, v in K.items()}, clipped=report)
    return gains, V, info

# ---------------------------------------------------------------- the map

def key_ranges(notes, ext_lo, ext_hi):
    ns = sorted(set(notes))
    out = {}
    for i, n in enumerate(ns):
        lo = ns[i - 1] + (n - ns[i - 1] - 1) // 2 + 1 if i > 0 else max(0, n - ext_lo)
        hi = n + (ns[i + 1] - n - 1) // 2 if i + 1 < len(ns) else min(127, n + ext_hi)
        out[n] = (lo, hi)
    return out

def name_of(r):
    st = os.path.splitext(os.path.basename(r['src']))[0]
    st = re.sub(r'[^A-Za-z0-9_#\-]+', '_', st)
    return st + ('_soft' if r.get('darken') else '')

def build(spec):
    iid = spec['id']
    print(f"== {iid}", flush=True)
    recs = [dict(r) for r in spec['collect']()]
    if spec.get('select'):
        recs = spec['select'](recs)
    if not recs:
        raise SystemExit(f"{iid}: no recordings")
    keys = ('trim', 'mono', 'pitch', 'pitched', 'level', 'release', 'declick')
    sub = {k: spec[k] for k in keys if k in spec}
    with Pool(int(os.environ.get('JOBS', '8'))) as p:
        recs = p.map(process, [(r, sub) for r in recs], chunksize=2)
        if spec.get('best_takes'):
            # the steadiest takes of each note: their pitch wanders least
            by = collections.defaultdict(list)
            for r in recs:
                by[(r['note'], r['layer'], r['trigger'])].append(r)
            kept = []
            bt = spec['best_takes']
            for k, g in sorted(by.items()):
                n = bt.get((k[2], k[1]), bt.get(k[1], 1)) if isinstance(bt, dict) else bt
                # unclipped first, then the steadiest pitch, then the take's own order
                g.sort(key=lambda r: (r.get('clip_run', 0) if r.get('clip_run', 0) > 3 else 0, len(r.get('declicked') or []),
                                      r.get('spread') if r.get('spread') is not None else 0, r['rr']))
                if len(g) > n and (any(r.get('clip_run', 0) > 3 for r in g) or os.environ.get('VERBOSE')):
                    print(f"  {nname(k[0])} layer {k[1]} {k[2]}: kept takes {[r['rr'] for r in g[:n]]} of {len(g)} "
                          f"(clipped runs {[r.get('clip_run', 0) for r in g]})")
                for i, r in enumerate(sorted(g[:n], key=lambda r: r['rr'])):
                    kept.append(dict(r, rr=i + 1))
            recs = kept
        if spec.get('soft_layer'):
            # recorded at one dynamic: a darkened copy of each as the soft layer
            soft = [dict({k: v for k, v in r.items() if k not in ('y',)}, layer=1, darken=spec['soft_layer']) for r in recs]
            for r in recs:
                r['layer'] = 2
            recs += p.map(process, [(r, sub) for r in soft], chunksize=2)
    att = [r for r in recs if r['trigger'] == 'attack']
    rel = [r for r in recs if r['trigger'] == 'release']
    # pitch
    tune_over = spec.get('tune_over', 2.0)
    cs = [r['cents'] for r in att if r.get('cents') is not None]
    none = [os.path.basename(r['src']) for r in att if spec.get('pitched', True) and r.get('cents') is None]
    if cs:
        far = sorted(((r['cents'], os.path.basename(r['src'])) for r in att if r.get('cents') is not None and abs(r['cents']) > 5), key=lambda c: -abs(c[0]))
        print(f"  pitch: {len(cs)} measured, median {np.median(cs):+.1f} c, |median| {np.median(np.abs(cs)):.1f}, worst {max(cs, key=abs):+.1f}, "
              f"{len(far)} over 5 c (retuned), unmeasured {none}")
    for r in att:
        c = r.get('cents')
        r['tune'] = -round(c) if c is not None and abs(c) > tune_over else 0
        r['tune'] += spec.get('tune_all', 0)
    # levels
    gains, V, info = plan_levels(spec, recs)
    print(f"  layers: loudness {info['layer_loud']}, natural steps {info['natural_steps']} dB, offsets {info['layer_offset']} dB")
    for l in info['clipped']:
        print('    ' + l)
    for r in att:
        r['gain_db'] = gains[id(r)]
        r['target'] = r['loud'] + r['gain_db']
    # a release sound keeps its note's level plan: its note's attack gain at the layer it plays with, plus
    # the spec's release level
    if rel:
        rs = spec.get('release', {})
        for r in rel:
            twins = [a for a in att if a['note'] == r['note']]
            near = min(twins or att, key=lambda a: (abs(a['note'] - r['note']), -a['layer']))
            # the release regions play at every velocity; their level follows the loudest layer's
            top = [a for a in att if a['note'] == near['note'] and a['layer'] == max(x['layer'] for x in att)]
            r['gain_db'] = float(np.median([a['gain_db'] for a in top] or [near['gain_db']])) + rs.get('db', -12.0)
    # one gain for the instrument: the loudest recording peaks at -1 dBFS
    peaks = [r['peak'] * proc.undb(r['gain_db']) for r in recs]
    top = max(peaks)
    g0 = proc.db(proc.undb(spec.get('peak_db', -1.0)) / top)
    print(f"  gain {g0:+.1f} dB on top of each recording's own (loudest peak {proc.db(top):.1f} dBFS before)")
    # write
    out_dir = os.path.join(STAGE, iid, 'samples', iid)
    shutil.rmtree(os.path.join(STAGE, iid), ignore_errors=True)
    os.makedirs(out_dir)

    names = set()
    for r in recs:
        n = spec.get('rename', name_of)(r)
        while n in names:
            n += '_'
        names.add(n)
        r['name'] = n
        y = r['y'].astype(np.float64) * proc.undb(r['gain_db'] + g0)
        r['pad'] = int(round(spec.get('pad_ms', 0) * 1e-3 * r['sr']))
        if r['pad']:
            y = np.concatenate([np.zeros((r['pad'], y.shape[1])), y])
        proc.write16(os.path.join(out_dir, n + '.wav'), y, r['sr'])
        r['frames'] = len(y) * y.shape[1]
    # the map
    lines = [f"// {spec['label']}: made for music2 from {spec['credit_short']}.", '']
    hand = spec.get('hand', {})
    lines += ['<global>', f"amp_veltrack={spec.get('level', {}).get('vt', 0.6) * 100:g}"]
    if 'release' in hand:
        lines.append(f"ampeg_release={hand['release']:g}")
    lines.append('')
    ext = spec.get('ext', (2, 2))
    regions = []
    for k, (lo_v, hi_v) in sorted(spec['layers'].items()):
        lv = [r for r in att if r['layer'] == k]
        allnotes = sorted(set(r['note'] for r in att))
        kr = key_ranges(allnotes, *ext)
        for n in allnotes:
            takes = sorted([r for r in lv if r['note'] == n], key=lambda r: r['rr'])
            vol = 0.0
            if not takes:
                # this note wasn't recorded in this layer: the nearest layer's takes, at this layer's level
                other = sorted(set(r['layer'] for r in att if r['note'] == n), key=lambda j: abs(j - k))[0]
                takes = sorted([r for r in att if r['note'] == n and r['layer'] == other], key=lambda r: r['rr'])
                vol = V[k] - V[other]
            for i, r in enumerate(takes):
                regions.append(dict(r=r, keys=kr[n], vel=(lo_v, hi_v), seq=(i + 1, len(takes)), vol=vol, trig='attack'))
    if rel:
        rk = key_ranges(sorted(set(r['note'] for r in rel)), 127, 127)
        for n in sorted(set(r['note'] for r in rel)):
            takes = sorted([r for r in rel if r['note'] == n], key=lambda r: r['rr'])
            for i, r in enumerate(takes):
                regions.append(dict(r=r, keys=rk[n], vel=(1, 127), seq=(i + 1, len(takes)), vol=0.0, trig='release'))
    for g in regions:
        r = g['r']
        op = [f"sample=samples/{iid}/{r['name']}.wav", f"lokey={g['keys'][0]}", f"hikey={g['keys'][1]}",
              f"pitch_keycenter={r['note']}", f"lovel={g['vel'][0]}", f"hivel={g['vel'][1]}"]
        if g['seq'][1] > 1:
            op += [f"seq_length={g['seq'][1]}", f"seq_position={g['seq'][0]}"]
        if g['trig'] == 'release':
            op.append('trigger=release')
        tune = r.get('tune', 0)
        if g['trig'] == 'release':
            twin = [a for a in att if a['note'] == r['note']]
            tune = twin[0]['tune'] if twin else 0
        if tune:
            op.append(f"tune={tune}")
        if abs(g['vol']) > 0.05:
            op.append(f"volume={g['vol']:.1f}")
        if r['pad']:
            op.append(f"offset={r['pad']}")
        lines.append('<region> ' + ' '.join(op))
    sfz = os.path.join(STAGE, iid, f"{iid}.sfz")
    open(sfz, 'w').write('\n'.join(lines) + '\n')
    json.dump([{k: v for k, v in r.items() if k != 'y'} for r in recs], open(os.path.join(STAGE, iid, 'recs.json'), 'w'), indent=0, default=float)
    # import
    tmp = os.path.join(IMPORTED, iid)
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(IMPORTED, exist_ok=True)
    shutil.copy(spec['licence'], os.path.join(STAGE, iid, 'LICENSE'))
    cmd = [M2, 'pack', 'import-sfz', sfz, tmp, '--name', f"@m2/{iid}", '--label', spec['label'], '--category', spec['category'],
           '--license', spec.get('license', 'CC0-1.0')]
    p = subprocess.run(cmd, capture_output=True, text=True)
    print('  ' + (p.stdout + p.stderr).strip().replace('\n', '\n  '))
    if p.returncode:
        raise SystemExit(f"{iid}: the import failed")
    imp = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(('left out', 'changed', 'ignored'))]
    frames = sum(r['frames'] for r in recs)
    vel_layers = len(spec['layers'])
    stats = dict(files=len(recs), frames=frames, mem_mb=frames * 4 / 1e6, layers=vel_layers,
                 rr=max(collections.Counter((r['layer'], r['note']) for r in att).values()),
                 notes=len(set(r['note'] for r in att)), releases=len(rel), loops=0,
                 lo=min(g['keys'][0] for g in regions if g['trig'] == 'attack'), hi=max(g['keys'][1] for g in regions if g['trig'] == 'attack'),
                 levels=info, pitch=dict(median=float(np.median(cs)) if cs else None, n=len(cs),
                                         retuned=sum(1 for r in att if r['tune'])), faded=sum(1 for r in recs if r.get('faded')),
                 len_s=dict(median=float(np.median([r['len_s'] for r in recs])), max=float(max(r['len_s'] for r in recs))))
    stats['import'] = imp
    json.dump(stats, open(os.path.join(STAGE, iid, 'stats.json'), 'w'), indent=1)
    install(spec, tmp)
    dc = [(os.path.basename(r['src']), r['declicked']) for r in recs if r.get('declicked') and not r.get('darken')]
    stats['declicked'] = dc
    json.dump(stats, open(os.path.join(STAGE, iid, 'stats.json'), 'w'), indent=1)
    if dc:
        print(f"  clicks repaired (each filled from the sound around it): {dc}")
    print(f"  {len(recs)} recordings ({len(rel)} release), {stats['notes']} notes, {vel_layers} layers, takes up to {stats['rr']}, "
          f"{frames * 4 / 1e6:.0f} MB in memory, {stats['faded']} faded in; lengths median {stats['len_s']['median']:.2f} s", flush=True)
    return stats

def toml_line(k, v):
    if isinstance(v, str):
        return f"{k} = {json.dumps(v)}"
    if isinstance(v, bool):
        return f"{k} = {'true' if v else 'false'}"
    if isinstance(v, float):
        return f"{k} = {v:g}"
    if isinstance(v, list):
        return f"{k} = [{', '.join(json.dumps(x) for x in v)}]"
    return f"{k} = {v}"

def install(spec, tmp, samples=True):
    """The imported instrument into its pack: its samples, and its toml with the hand settings."""
    iid, pack = spec['id'], spec['pack']
    dest = os.path.join(PACKS, pack)
    os.makedirs(os.path.join(dest, 'instruments'), exist_ok=True)
    if samples:
        shutil.rmtree(os.path.join(dest, 'samples', iid), ignore_errors=True)
        shutil.copytree(os.path.join(tmp, 'samples', iid), os.path.join(dest, 'samples', iid))
    src = open(os.path.join(tmp, 'instruments', f"{iid}.toml")).read()
    head, body = src.split('[[region]]', 1)
    kv = collections.OrderedDict()
    first = None
    for line in head.splitlines():
        if line.startswith('#'):
            first = first or line
            continue
        if not line.strip():
            continue
        k, v = line.split('=', 1)
        kv[k.strip()] = v.strip()
    from tags import fit
    kv['description'] = json.dumps(spec['description'])
    kv['tags'] = '[' + ', '.join(json.dumps(t) for t in fit(spec['tags'])) + ']'
    hand = dict(spec.get('hand', {}))
    levels = os.path.join(HERE, 'levels.json')
    if 'level' not in hand and os.path.exists(levels) and iid in json.load(open(levels)):
        hand['level'] = float(json.load(open(levels))[iid])
    for k, v in hand.items():
        kv[k] = toml_line(k, v).split(' = ', 1)[1]
    order = ['label', 'category', 'description', 'tags', 'engine', 'mode', 'tune', 'level', 'attack', 'release',
             'velocity', 'voices', 'turns']
    out = [first or f"# Made by `m2 pack import-sfz` from {iid}.sfz."]
    if spec.get('why'):
        out += ['# ' + l for l in spec['why'].strip().splitlines()]
    if 'level' in hand:
        out.append("# level: so a short phrase plays at about -22 LUFS, as the grand piano and @m2/synths' keys do, peaks under -3 dBFS.")
    for k in order:
        if k in kv:
            out.append(f"{k} = {kv[k]}")
    for k in kv:
        if k not in order:
            out.append(f"{k} = {kv[k]}")
    open(os.path.join(dest, 'instruments', f"{iid}.toml"), 'w').write('\n'.join(out) + '\n\n[[region]]' + body)

def load(path):
    s = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    m = importlib.util.module_from_spec(s)
    sys.modules[s.name] = m
    s.loader.exec_module(m)
    return m

if __name__ == '__main__':
    mod = load(sys.argv[1])
    which = sys.argv[2:]
    for sp in mod.INSTRUMENTS:
        if 'all' in which or sp['id'] in which:
            if sp.get('build'):
                sp['build'](sp)
            else:
                build(sp)
