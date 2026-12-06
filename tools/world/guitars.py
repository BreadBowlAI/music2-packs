"""@m2/hollow-body-guitars from Karoryfer Samples' Black and Green Guitars (CC0): each program imported with
`m2 pack import-sfz` from its own SFZ, then fitted to memory and music2 by hand:

- the SFZ's sample paths start `../Samples` (beside its Programs folder), which an import may not leave, so
  each program is imported through a copy of it beside Programs that says `default_path=Programs/` and
  includes `Programs/…`: the program's own text otherwise;
- 1 of the 4 takes kept for the picked notes, 2 for the muted ones (memory: the Sampler holds every recording whole, gaps #22);
- the release sounds turned down 12.2 dB, as the SFZ's own Release volume control (CC 27, which the import
  can't keep) starts at 31 of 127;
- each recording measured and its region tuned when more than 5 cents off; trimmed (silence before, the tail
  under -60 dB), 16-bit, one gain for the instrument.

    python -I guitars.py [id …]
"""
import json, math, os, re, shutil, subprocess, sys, tomllib, collections
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proc, wavlib
from build import WORK, PACKS, M2, STAGE

KBG = os.path.join(WORK, 'src', 'kbg')
PACK = 'hollow-body-guitars'
CREDIT = 'Karoryfer Samples (Black And Green Guitars, CC0)'

INSTRUMENTS = [
    dict(id='green-guitar', program='04-green_twang', label='Green Guitar', category='Guitar',
         description='A green Gretsch Anniversary hollow-body guitar, picked clean: bright and twangy, three layers, with the string\'s sound as you let go',
         tags=['guitar', 'gretsch', 'clean', 'twang', 'hollow-body', 'plucked'],
         hand=dict(velocity=0.5, voices=24, release=0.25), takes=1),
    dict(id='green-guitar-muted', program='05-green_staccato', label='Green Guitar (Muted)', category='Guitar',
         description='The green Gretsch played short and palm-muted: plucky, percussive notes for riffs',
         tags=['guitar', 'gretsch', 'muted', 'staccato', 'plucked'],
         hand=dict(velocity=0.5, voices=24), takes=2, pitch_at=(-0.04, 0.3)),
    dict(id='black-guitar', program='07-black_twang', label='Black Guitar', category='Guitar',
         description='A black Höfner Club hollow-body guitar, picked clean: warm, round and woody, three layers, with the string\'s sound as you let go',
         tags=['guitar', 'hofner', 'clean', 'jazz', 'hollow-body', 'plucked'],
         hand=dict(velocity=0.5, voices=24, release=0.25), takes=1),
    dict(id='black-guitar-muted', program='08-black_staccato', label='Black Guitar (Muted)', category='Guitar',
         description='The black Höfner played short and palm-muted: soft, thumpy notes for riffs',
         tags=['guitar', 'hofner', 'muted', 'staccato', 'plucked'],
         hand=dict(velocity=0.5, voices=24), takes=2, pitch_at=(-0.04, 0.3)),
]
for _sp in INSTRUMENTS:
    _sp['pack'] = PACK
    _sp['source'] = 'Karoryfer'

RELEASE_DB = 20 * math.log10(31 / 127)  # -12.25 dB
TAKES = 2

def derived(sp):
    """A copy of the program beside Programs, its paths made from there."""
    s = open(os.path.join(KBG, 'Programs', sp['program'] + '.sfz'), encoding='utf-8').read()
    s = s.replace('<control>', '<control>\ndefault_path=Programs/', 1)
    s = s.replace('#include "', '#include "Programs/')
    p = os.path.join(KBG, f"m2-{sp['program']}.sfz")
    open(p, 'w').write(s)
    return p

def toml_value(v):
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, list):
        return '[' + ', '.join(toml_value(x) for x in v) + ']'
    if isinstance(v, float):
        return f'{v:g}'
    return str(v)

def build(sp):
    iid = sp['id']
    print(f'== {iid}')
    sfz = derived(sp)
    tmp = os.path.join(WORK, 'imported', iid)
    shutil.rmtree(tmp, ignore_errors=True)
    p = subprocess.run([M2, 'pack', 'import-sfz', sfz, tmp, '--name', f'@m2/{iid}', '--label', sp['label'],
                        '--category', sp['category']], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip()
    print('  ' + out.replace('\n', '\n  '))
    if p.returncode:
        raise SystemExit('import failed')
    notes = [l for l in out.splitlines() if l.startswith(('left out', 'changed', 'ignored'))]
    src_toml = open(os.path.join(tmp, 'instruments', iid + '.toml')).read()
    doc = tomllib.loads(src_toml)
    regions = doc['region']
    takes = sp['takes']
    # 2 of the 4 takes
    kept = []
    for r in regions:
        rr = r.get('round_robin')
        if rr and rr[1] > takes:
            if rr[0] > takes:
                continue
            if takes > 1:
                r['round_robin'] = [rr[0], takes]
            else:
                del r['round_robin']
        kept.append(r)
    print(f'  takes: {len(regions)} regions -> {len(kept)} ({takes} of each 4)')
    # the recordings, processed once each
    files = sorted(set(r['file'] for r in kept))
    data = {}
    for f in files:
        x, sr = sf.read(os.path.join(tmp, f), always_2d=True)
        rel = any(r['file'] == f and r.get('trigger') == 'release' for r in kept)
        y, _ = proc.trim(x, sr, lead_db=-40 if not rel else -50, pre_ms=3, fade_in_ms=1, tail_db=-60, max_s=6, max_fade_s=1.5)
        data[f] = (y, sr)
    peak = max(np.abs(y).max() for y, _ in data.values())
    gain = proc.undb(-1.0) / peak
    print(f'  gain {proc.db(gain):+.1f} dB')
    # pitch: each attack recording against its root
    tunes = {}
    worst = []
    for r in kept:
        if r.get('trigger') == 'release' or r['file'] in tunes:
            continue
        y, sr = data[r['file']]
        f = wavlib.measure_pitch(y, sr, wavlib.hz(r['root']), start_s=sp.get('pitch_at', (-0.3, 1.0))[0], seg_s=sp.get('pitch_at', (-0.3, 1.0))[1], harmonics=(1, 2))
        c = wavlib.cents(f, wavlib.hz(r['root'])) if f else None
        tunes[r['file']] = c
        if c is not None and abs(c) > 5:
            worst.append((os.path.basename(r['file']), round(c, 1)))
    cs = [c for c in tunes.values() if c is not None]
    print(f'  pitch: {len(cs)} measured, median {np.median(cs):+.1f} c, {len(worst)} over 5 c: {worst[:12]}')
    for r in kept:
        c = tunes.get(r['file'])
        if c is not None and abs(c) > 5 and r.get('trigger') != 'release':
            r['tune'] = r.get('tune', 0) - round(c)
        if r.get('trigger') == 'release':
            r['volume'] = round(r.get('volume', 0) + RELEASE_DB, 2)
    # write
    dest = os.path.join(PACKS, PACK)
    for f in files:
        y, sr = data[f]
        o = os.path.join(dest, f)
        os.makedirs(os.path.dirname(o), exist_ok=True)
        proc.write16(o, y * gain, sr)
    head = {k: v for k, v in doc.items() if k != 'region'}
    head['description'] = sp['description']
    from tags import fit
    head['tags'] = fit(sp['tags'])
    head.update(sp['hand'])
    lv = os.path.join(HERE, 'levels.json')
    if os.path.exists(lv) and iid in json.load(open(lv)):
        head['level'] = float(json.load(open(lv))[iid])
    order = ['label', 'category', 'description', 'tags', 'engine', 'mode', 'tune', 'level', 'attack', 'release',
             'velocity', 'voices', 'turns']
    lines = [src_toml.splitlines()[0],
             f'# Set by hand: {takes} of its 4 takes (memory); release sounds 12.2 dB down, as the SFZ\'s Release volume',
             f'# (CC 27) starts; velocity 0.5, as its layers each reach full level at their top velocity.']
    if 'level' in head:
        lines.append("# level: so a short phrase plays at about -22 LUFS, as the grand piano and @m2/synths' keys do, peaks under -3 dBFS.")
    for k in order:
        if k in head:
            lines.append(f'{k} = {toml_value(head[k])}')
    for r in kept:
        lines.append('')
        lines.append('[[region]]')
        for k in ['file', 'root', 'keys', 'velocity', 'round_robin', 'trigger', 'loop', 'tune', 'volume', 'pan', 'offset', 'group', 'off_by']:
            if k in r:
                lines.append(f'{k} = {toml_value(r[k])}')
    os.makedirs(os.path.join(dest, 'instruments'), exist_ok=True)
    open(os.path.join(dest, 'instruments', iid + '.toml'), 'w').write('\n'.join(lines) + '\n')
    frames = sum(len(y) * y.shape[1] for y, _ in data.values())
    vels = sorted(set(tuple(r.get('velocity', [1, 127])) for r in kept if r.get('trigger') != 'release'))
    st = dict(files=len(files), loops=0, frames=frames, layers=len(vels), rr=takes,
              notes=len(set(r['root'] for r in kept)), import_=notes)
    os.makedirs(os.path.join(STAGE, iid), exist_ok=True)
    json.dump(dict(st, **{'import': notes}), open(os.path.join(STAGE, iid, 'stats.json'), 'w'), indent=1)
    print(f'  {len(files)} recordings, {frames * 4 / 1e6:.0f} MB in memory')

# for pack.py and demo.py
META = dict(
    title='Hollow-Body Guitars',
    description="Karoryfer Samples' Black and Green Guitars: a Gretsch and a Höfner hollow-body, picked clean and muted (CC0)",
    tags=['guitar', 'pluck', 'clean', 'jazz', 'acoustic', 'warm'],
    authors=['Karoryfer Samples (recordings)', 'music2'],
    in_short="Karoryfer Samples' Black and Green Guitars: two hollow-body guitars, a green Gretsch Anniversary and a "
             "black Höfner Club, recorded note by note, picked clean and palm-muted (CC0).",
    body='''## What was changed from the SFZ

Each instrument is one of the library's own SFZ programs (`04-green_twang`, `05-green_staccato`,
`07-black_twang`, `08-black_staccato`), imported with `m2 pack import-sfz` through a copy beside its Programs
folder (its sample paths start `../Samples`, which an import may not leave). Then, by hand: 1 of each picked
note's 4 takes and 2 of each muted note's (memory); the release sounds 12.2 dB down, as the SFZ's Release volume control starts there; each
recording measured and tuned when more than 5 cents off; silence before each trimmed, the tail cut under
-60 dB; 16-bit.''',
    credits='Recordings, photos and SFZ: Karoryfer Samples (Brian Wood), "Black And Green Guitars", CC0 1.0 '
            '(github.com/sfzinstruments/karoryfer.black-and-green-guitars). Imported for music2 with `m2 pack import-sfz`.',
    licence_file=os.path.join(KBG, 'LICENSE'),
    left_out=['The key-switch programs (01 to 03): a Sampler has no key switches, so each way of playing is its own instrument.', 'Hammer-ons (06) and behind-the-bridge notes (09); the combo programs (10, 11: both guitars at once, which two tracks do).', "Feedback, the unison voices, tailpiece bends and the vibrato LFOs: each plays only with a controller moved, or is an SFZ feature the Sampler doesn't have.", "3 of each picked note's 4 takes, and 2 of each muted note's 4 (memory)."],
)

if __name__ == '__main__':
    which = sys.argv[1:] or [sp['id'] for sp in INSTRUMENTS]
    for sp in INSTRUMENTS:
        if sp['id'] in which:
            build(sp)
