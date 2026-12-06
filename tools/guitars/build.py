"""Build one instrument of a recorded pack: read its recordings, measure their pitch, trim them,
find loops, write 16-bit WAVs and an SFZ, import the SFZ with `m2 pack import-sfz`, and put the
instrument into its pack's folder.

    python -I build.py <specs module> <instrument id | all> [--dry]
"""
import importlib.util, json, math, os, re, shutil, subprocess, sys, collections
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wavlib, proc

WORK = os.path.dirname(HERE)
VCSL = os.path.join(WORK, 'src', 'vcsl')
STAGE = os.path.join(WORK, 'stage')
PACKS = os.path.join(WORK, 'packs')
M2 = os.environ.get('M2', '/home/jerry/m2-runs/instruments/world/bin/m2')

DYN = {'ppp': 0, 'pp': 1, 'p': 2, 'mp': 3, 'mf': 4, 'f': 5, 'ff': 6, 'fff': 7,
       'soft': 2, 'quiet': 2, 'medium': 4, 'med': 4, 'loud': 6}

def note_of(stem):
    """The note named in a file name (C4 = 60 as written), or None."""
    for m in re.finditer(r'(?:^|[_\- ])([A-Ga-g])([#b]?)(-?\d)(?=$|[_\- .])', stem):
        n = wavlib.NOTE[m.group(1).upper()] + {'#': 1, 'b': -1, '': 0}[m.group(2)]
        return 60 + n + 12 * (int(m.group(3)) - 4)
    return None

def rr_of(stem):
    m = re.search(r'(?:rr|RR|_r)(\d+)', stem)
    return int(m.group(1)) if m else 1

def vel_of(stem, strip=False):
    m = re.search(r'(?:^|_)(?:vl|v)(\d)(?=_|$)', stem)
    if m:
        return int(m.group(1))
    for t in re.split(r'[_\- ]', stem):
        t = t.lower()
        if strip:
            t = t.rstrip('0123456789')
        if t in DYN:
            return DYN[t]
    return 0

def files(folder, pattern=r'.*\.wav$'):
    base = os.path.join(VCSL, folder) if not os.path.isabs(folder) else folder
    out = []
    for dp, _, fs in os.walk(base):
        for f in sorted(fs):
            if re.search(pattern, f, re.I):
                out.append(os.path.join(dp, f))
    return sorted(out)

def layer_ranges(n, splits=None):
    if splits:
        b = [1] + [s + 1 for s in splits] + [128]
        return [(b[i], b[i + 1] - 1) for i in range(n)]
    edges = [round(1 + i * 127 / n) for i in range(n + 1)]
    edges[-1] = 128
    return [(edges[i], edges[i + 1] - 1) for i in range(n)]

def key_ranges(notes, ext_lo, ext_hi, lo_limit=0, hi_limit=127):
    ns = sorted(set(notes))
    out = {}
    for i, n in enumerate(ns):
        lo = ns[i - 1] + (n - ns[i - 1] - 1) // 2 + 1 if i > 0 else max(lo_limit, n - ext_lo)
        hi = n + (ns[i + 1] - n - 1) // 2 if i + 1 < len(ns) else min(hi_limit, n + ext_hi)
        out[n] = (lo, hi)
    return out

def measure(spec, recs):
    """Each pitched attack recording's pitch: sets rec['cents'] (from its note) and rec['f0']."""
    shift = spec.get('octave', 'auto')
    if shift == 'auto':
        votes = collections.Counter()
        for r in recs:
            if r['trigger'] != 'attack':
                continue
            x, sr = proc.read(r['src'])
            k = wavlib.octave_of(x, sr, r['note'])
            if k is not None:
                votes[k] += 1
        shift = votes.most_common(1)[0][0] if votes else 0
        print(f"  octave votes {dict(votes)} -> shift {shift}")
    spec['_shift'] = shift
    for r in recs:
        r['note'] += shift
    for r in recs:
        if r['trigger'] != 'attack' or not spec.get('pitched', True):
            continue
        x, sr = proc.read(r['src'])
        f = wavlib.measure_pitch(x, sr, wavlib.hz(r['note']), harmonics=spec.get('harmonics'), tol=spec.get('pitch_tol', 35),
                                 start_s=spec.get('pitch_start'), seg_s=spec.get('pitch_len'))
        if f is None:
            # further off than the window: look wider before giving up
            f = wavlib.measure_pitch(x, sr, wavlib.hz(r['note']), harmonics=spec.get('harmonics'), tol=60,
                                     start_s=spec.get('pitch_start'), seg_s=spec.get('pitch_len'))
            print(f"    {os.path.basename(r['src'])}: measured only in a wider window: {wavlib.cents(f, wavlib.hz(r['note'])):+.1f} c" if f else f"    {os.path.basename(r['src'])}: no pitch found, left as recorded")
        r['f0'] = f
        r['cents'] = wavlib.cents(f, wavlib.hz(r['note'])) if f else None
        if f and spec.get('relabel'):
            # tuned to its maker's scale: the note it is nearest to, whatever its file says
            m = 69 + 12 * math.log2(f / 440)
            if round(m) != r['note']:
                print(f"    {os.path.basename(r['src'])}: named {r['note']}, nearest {round(m)} ({(m - round(m)) * 100:+.0f} c)")
            r['note'] = round(m)
            r['cents'] = (m - round(m)) * 100

def build(spec, dry=False):
    iid = spec['id']
    print(f"== {iid}")
    recs = [dict(r) for r in spec['collect']()]
    if not recs:
        raise SystemExit(f"{iid}: no recordings")
    if spec.get('loop'):
        # a held note is heard mostly in its loop, which is found in the steady part after the attack
        spec.setdefault('pitch_start', -0.4)
        spec.setdefault('pitch_len', 1.5)
    if spec.get('pitched', True) and spec.get('measure', True):
        measure(spec, recs)
    if spec.get('select'):
        recs = spec['select'](recs)
    # takes: keep at most rr_max of each (art, trigger, note, vel)
    rr_max = spec.get('rr_max', 99)
    groups = collections.defaultdict(list)
    for r in recs:
        groups[(r.get('art', ''), r['trigger'], r['note'], r['vel'])].append(r)
    keep = []
    for k, g in groups.items():
        g.sort(key=lambda r: r['rr'])
        keep += g[:rr_max]
    recs = keep
    # pitch table
    if spec.get('pitched', True) and spec.get('measure', True):
        bad = [r for r in recs if r['trigger'] == 'attack' and r.get('cents') is not None and abs(r['cents']) > 5]
        none = [r for r in recs if r['trigger'] == 'attack' and r.get('cents') is None]
        cs = [r['cents'] for r in recs if r.get('cents') is not None]
        if cs:
            print(f"  pitch: {len(cs)} measured, median {np.median(cs):+.1f} c, worst {max(cs, key=abs):+.1f} c, {len(bad)} over 5 c, {len(none)} unmeasured")
        for r in sorted(bad, key=lambda r: r['note']):
            print(f"    {os.path.basename(r['src'])}: {r['cents']:+.1f} c")
    # read, trim
    t = spec.get('trim', {})
    for r in recs:
        x, sr = proc.read(r['src'])
        tt = dict(t)
        if r['trigger'] == 'release':
            tt.update(spec.get('trim_release', {}))
        y, s0 = proc.trim(x, sr, **tt)
        if r['trigger'] == 'release' and spec.get('release_fade_in'):
            # it starts as the held note ends: fade it in as the held note fades out (the release), so the
            # two cross rather than add
            n = min(len(y), int(spec['release_fade_in'] * sr))
            y = y.copy()
            y[:n] *= np.linspace(0, 1, n)[:, None]
        if spec.get('mono'):
            y = y.mean(axis=1, keepdims=True)
        r['y'], r['sr'] = y, sr
    # gain: the loudest recording peaks at `peak_db`
    peak = max(np.abs(r['y']).max() for r in recs)
    gain = proc.undb(spec.get('peak_db', -1.0)) / peak
    print(f"  gain {proc.db(gain):+.1f} dB (loudest peak {proc.db(peak):.1f} dBFS)")
    for r in recs:
        r['y'] = r['y'] * gain
    # layer levels
    by_vel = collections.defaultdict(list)
    for r in recs:
        if r['trigger'] == 'attack':
            by_vel[r['vel']].append(np.abs(r['y']).max())
    vels = sorted(by_vel)
    print('  layers: ' + ', '.join(f"{v}: {len(by_vel[v])} at {proc.db(float(np.median(by_vel[v]))):.1f} dBFS" for v in vels))
    # loops and tails
    out_dir = os.path.join(STAGE, iid, 'samples', iid)
    if not dry:
        shutil.rmtree(os.path.join(STAGE, iid), ignore_errors=True)
        os.makedirs(out_dir)
    extra = []
    for r in recs:
        r['name'] = spec.get('rename', lambda r: os.path.splitext(os.path.basename(r['src']))[0])(r)
        r['name'] = re.sub(r'[^A-Za-z0-9_#\-]+', '_', r['name'])
        y, sr = r['y'], r['sr']
        if r['trigger'] == 'attack' and spec.get('loop'):
            la = dict(spec.get('loop_args', {}))
            z = proc.sustain_zone(y, sr)
            if z:
                z = (z[0], min(z[1], z[0] + int(la.pop('search_s', 4.5) * sr)))
            lp = proc.find_loop(y, sr, f0=r.get('f0'), zone=z, **la) if z else None
            if lp:
                s, e, sc = lp
                click = proc.seam_click(y, s, e, sr)
                r['loop'] = (s, e)
                r['loop_score'] = (sc, click)
                if spec.get('tail_release'):
                    # the recording's own end, from where the key was let go, plays as a release sound
                    z = proc.sustain_zone(y, sr)
                    off = z[1] + int(0.08 * sr)
                    if off - int(0.03 * sr) > e + int(0.1 * sr):
                        tail = y[off - int(0.03 * sr):].copy()
                        n = min(len(tail), int(spec.get('hand', {}).get('release', 0.02) * sr))
                        tail[:n] *= np.linspace(0, 1, n)[:, None]
                        tail = proc.trim_end(tail, sr, spec.get('tail_db', -60), 60, peak=np.abs(y).max())
                        extra.append(dict(r, trigger='release', y=tail, name=r['name'] + '_tail', loop=None, loop_score=None, rr=r['rr']))
                # seamless: the end crossfaded into what comes before the start; then cut
                y = proc.bake_loop(y, s, e, sr, spec.get('xfade', 0.12), spec.get('keep_after', 0.3))
                r['loop_score'] = (sc, proc.seam_click(y, s, e, sr))
                r['y'] = y
            else:
                r['loop'] = None
                print(f"    no clean loop: {r['name']} ({len(y) / sr:.1f} s): it fades")
    recs += extra
    # map
    arts = sorted(set(r.get('art', '') for r in recs))
    lines = [f"// {spec['label']}: made for music2 from the Versilian Community Sample Library (VCSL, CC0)."
             if not spec.get('credit') else f"// {spec['credit']}", '']
    g = dict(spec.get('global', {}))
    if 'velocity' in spec.get('hand', {}):
        g.setdefault('amp_veltrack', f"{spec['hand']['velocity'] * 100:g}")
    if 'release' in spec.get('hand', {}):
        g.setdefault('ampeg_release', f"{spec['hand']['release']:g}")
    lines.append('<global>')
    for k, v in g.items():
        lines.append(f"{k}={v}")
    lines.append('')
    loops_n = 0
    for art in arts:
        for trig in ('attack', 'release'):
            rs = [r for r in recs if r.get('art', '') == art and r['trigger'] == trig]
            if not rs:
                continue
            vl = sorted(set(r['vel'] for r in rs))
            vr = spec.get('vel_ranges', {}).get(art) or dict(zip(vl, layer_ranges(len(vl), spec.get('vel_splits'))))
            if spec.get('fixed_keys'):
                kr = None
            for v in vl:
                lv = [r for r in rs if r['vel'] == v]
                if not spec.get('fixed_keys'):
                    ext = spec.get('ext', (7, 7))
                    kr = key_ranges([r['note'] for r in lv], ext[0], ext[1])
                lo_v, hi_v = vr[v]
                bynote = collections.defaultdict(list)
                for r in lv:
                    bynote[r['note']].append(r)
                for n in sorted(bynote):
                    takes = sorted(bynote[n], key=lambda r: r['rr'])
                    for i, r in enumerate(takes):
                        k = (r['keys'] if spec.get('fixed_keys') else kr[n])
                        op = [f"sample=samples/{iid}/{r['name']}.wav", f"lokey={k[0]}", f"hikey={k[1]}",
                              f"pitch_keycenter={r.get('root', n)}", f"lovel={lo_v}", f"hivel={hi_v}"]
                        if len(takes) > 1:
                            op += [f"seq_length={len(takes)}", f"seq_position={i + 1}"]
                        if trig == 'release':
                            op.append('trigger=release')
                        if r.get('cents') is not None and abs(r['cents']) > spec.get('tune_over', 5) and spec.get('fix_tune', True) and trig == 'attack' and n >= spec.get('tune_min_note', 0):
                            op.append(f"tune={-round(r['cents'])}")
                            r['tuned'] = -round(r['cents'])
                        if trig == 'release' and spec.get('fix_tune', True):
                            # a release sound keeps its attack's correction
                            twin = [q for q in recs if q['trigger'] == 'attack' and q['src'] == r['src'] and q.get('tuned')]
                            if twin:
                                op.append(f"tune={twin[0]['tuned']}")
                        vol = spec.get('layer_db', {}).get(v, 0) + r.get('volume', 0)
                        if trig == 'release':
                            vol += spec.get('release_db', 0)
                        if vol:
                            op.append(f"volume={vol:g}")
                        if r.get('loop'):
                            op += ['loop_mode=loop_sustain', f"loop_start={r['loop'][0]}", f"loop_end={r['loop'][1]}"]
                            loops_n += 1
                        elif spec.get('oneshot') and trig == 'attack':
                            op.append('loop_mode=one_shot')
                        lines.append('<region> ' + ' '.join(op))
                lines.append('')
    stats = dict(files=len(recs), loops=loops_n,
                 frames=sum(len(r['y']) * r['y'].shape[1] for r in recs),
                 layers=max(len(set(r['vel'] for r in recs if r.get('art', '') == a and r['trigger'] == 'attack')) for a in arts), rr=max(collections.Counter((r.get('art', ''), r['trigger'], r['note'], r['vel']) for r in recs).values()),
                 notes=len(set(r['note'] for r in recs if r['trigger'] == 'attack')))
    for r in recs:
        if r.get('loop_score'):
            sc, click = r['loop_score']
            if sc < 0.95 or click > 2:
                print(f"    loop {r['name']}: match {sc:.3f}, seam {click:.1f}")
    if dry:
        print(f"  dry: {stats}")
        return stats
    top = max(np.abs(r['y']).max() for r in recs)
    if top > proc.undb(-0.3):
        print(f"  loops' crossfades peak at {proc.db(top):.2f} dBFS: all {proc.db(proc.undb(-0.5) / top):+.2f} dB")
        for r in recs:
            r['y'] = r['y'] * (proc.undb(-0.5) / top)
    for r in recs:
        proc.write16(os.path.join(out_dir, r['name'] + '.wav'), r['y'], r['sr'])
    sfz = os.path.join(STAGE, iid, f"{iid}.sfz")
    open(sfz, 'w').write('\n'.join(lines) + '\n')
    shutil.copy(os.path.join(WORK, 'src', 'vcsl-LICENSE') if not spec.get('licence') else spec['licence'], os.path.join(STAGE, iid, 'LICENSE'))
    tmp = os.path.join(WORK, 'imported', iid)
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    cmd = [M2, 'pack', 'import-sfz', sfz, tmp, '--name', f"@m2/{iid}", '--label', spec['label'],
           '--category', spec['category']]
    p = subprocess.run(cmd, capture_output=True, text=True)
    print('  ' + (p.stdout + p.stderr).strip().replace('\n', '\n  '))
    if p.returncode:
        raise SystemExit(f"{iid}: the import failed")
    stats['import'] = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(('left out', 'changed', 'ignored'))]
    json.dump(stats, open(os.path.join(STAGE, iid, 'stats.json'), 'w'), indent=1)
    install(spec, tmp)
    return stats

def install(spec, tmp):
    """Put the imported instrument into its pack: its samples and its toml, with the hand settings."""
    iid, pack = spec['id'], spec['pack']
    dest = os.path.join(PACKS, pack)
    os.makedirs(os.path.join(dest, 'instruments'), exist_ok=True)
    shutil.rmtree(os.path.join(dest, 'samples', iid), ignore_errors=True)
    shutil.copytree(os.path.join(tmp, 'samples', iid), os.path.join(dest, 'samples', iid))
    src = open(os.path.join(tmp, 'instruments', f"{iid}.toml")).read()
    head, body = src.split('[[region]]', 1)
    kv = collections.OrderedDict()
    comments = []
    for line in head.splitlines():
        if line.startswith('#') or not line.strip():
            if line.startswith('#'):
                comments.append(line)
            continue
        k, v = line.split('=', 1)
        kv[k.strip()] = v.strip()
    kv['description'] = json.dumps(spec['description'])
    if spec.get('tags'):
        from tags import fit
        kv['tags'] = '[' + ', '.join(json.dumps(t) for t in fit(spec['tags'])) + ']'
    hand = dict(spec.get('hand', {}))
    lv = os.path.join(HERE, 'levels.json')
    if os.path.exists(lv) and iid in json.load(open(lv)) and 'level' not in hand:
        hand['level'] = float(json.load(open(lv))[iid])
    for k, v in hand.items():
        kv[k] = json.dumps(v) if isinstance(v, str) else (f"{v:g}" if isinstance(v, float) else str(v))
    order = ['label', 'category', 'description', 'tags', 'engine', 'mode', 'tune', 'level', 'attack', 'release',
             'velocity', 'voices', 'turns']
    out = comments[:1]
    if spec.get('why'):
        out += ['# ' + l for l in spec['why'].splitlines()]
    if 'level' in hand and 'level' not in spec.get('hand', {}):
        out.append("# level: so a short phrase plays at about -22 LUFS, as the grand piano and @m2/synths' keys do, peaks under -3 dBFS.")
    for k in order:
        if k in kv:
            out.append(f"{k} = {kv[k]}")
    for k in kv:
        if k not in order:
            out.append(f"{k} = {kv[k]}")
    open(os.path.join(dest, 'instruments', f"{iid}.toml"), 'w').write('\n'.join(out) + '\n\n[[region]]' + body)

def load(path):
    s = importlib.util.spec_from_file_location('specs', path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

if __name__ == '__main__':
    mod = load(sys.argv[1])
    which = sys.argv[2]
    dry = '--dry' in sys.argv
    for sp in mod.INSTRUMENTS:
        if which in ('all', sp['id']) or (which.endswith('*') and sp['id'].startswith(which[:-1])):
            build(sp, dry)
