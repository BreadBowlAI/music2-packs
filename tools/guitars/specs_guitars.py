"""@m2/guitars: steel-string, nylon, clean electric and 12-string guitars, a 6-string banjo and a ukulele, recorded
(Meta Open Sound, FreePats and itsclipping's ganjo, all CC0)."""
import collections, json, os, re, shutil, subprocess
import numpy as np
import sources2 as S
import rec

PACK = 'guitars'
SRC = S.SRC
LIC = f'{SRC}/meta-steel-guitar/x/LICENSE'

# One string per note, as a guitarist plays it in first position: the lowest string that reaches the note
# at fret 4 or below, the high E from E4 up (Meta's own map, SPEC "String Selection").
def first_position(n):
    for s, lo, hi in (('LowE', 0, 44), ('A', 45, 49), ('D', 50, 54), ('G', 55, 58), ('B', 59, 63), ('HighE', 64, 127)):
        if lo <= n <= hi:
            return s
    return 'LowE'

def meta_select(recs):
    return [r for r in recs if r['string'] == first_position(r['note'])]

def nn(n):
    return ['C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B'][n % 12] + str(n // 12 - 1)

def meta_rename(kind):
    return lambda r: f"{kind}_{r['string']}_{['', 'soft', 'mid', 'hard'][r['layer']]}_{nn(r['note'])}"

def takes(recs, keep):
    """At most keep[layer] takes of each note and layer, the first ones."""
    out = []
    by = collections.defaultdict(list)
    for r in recs:
        by[(r['note'], r['layer'], r['trigger'])].append(r)
    for k, g in by.items():
        g.sort(key=lambda r: r['rr'])
        n = keep.get(k[1], 1) if isinstance(keep, dict) else keep
        for i, r in enumerate(g[:n]):
            out.append(dict(r, rr=i + 1))
    return out

GUITAR_WHY = ('Set by hand: one string for each note, the one a guitarist plays it on in first position; the string\n'
              'is damped over 0.3 s after the key is let go; each note retuned to within a few cents and its level\n'
              'evened out across the neck; the layers meet with a small step, and velocity adds the rest.')

LEVEL = dict(vt=0.6, steps=(0.5, 2.5), clip_db=22, keyboard_flat=0.75)

STEEL = dict(id='steel-guitar', pack=PACK, label='Steel-String Guitar', category='Guitar',
             description='A steel-string acoustic guitar, every note on the string a guitarist would play it on: soft, medium and hard picking, from warm to bright',
             tags=['guitar', 'acoustic', 'pluck', 'bright', 'pop', 'warm'],
             collect=lambda: S.meta('steel'), select=meta_select, rename=meta_rename('steel'),
             layers={1: (1, 48), 2: (49, 96), 3: (97, 127)}, mono=True, pad_ms=10, ext=(2, 3),
             trim=dict(pre_ms=2, tail_db=-42, max_s=6.0, fade_frac=0.25, fade_min=0.3, fade_max=1.5),
             pitch=dict(start=0.15, seg=0.8), level=LEVEL,
             hand=dict(mode='gate', release=0.3, voices=24),
             why=GUITAR_WHY, source='Meta Steel Guitar', licence=LIC,
             demo=dict(chord=[55, 59, 62], strum=[40, 47, 52, 56, 59, 64], held=57),
             credit_short="Meta Open Sound's Meta Steel Guitar (CC0)",
             credit='Steel-string guitar: Meta Steel Guitar, from Meta Open Sound by Meta Platforms, Inc.: '
                    'https://github.com/facebookincubator/Meta-open-sound (release meta-steel-guitar-v1.0.0). CC0 1.0.')

NYLON = dict(id='nylon-guitar', pack=PACK, label='Nylon Guitar', category='Guitar',
             description='A nylon-string classical guitar, every note on the string a guitarist would play it on: fingers when soft, a pick when harder, warm and woody',
             tags=['guitar', 'acoustic', 'classical', 'pluck', 'warm', 'soft'],
             collect=lambda: S.meta('nylon'), select=meta_select, rename=meta_rename('nylon'),
             # fingers up to 0.5, a light pick up to 0.82 (the default 0.8 plays it), a firm pick above
             layers={1: (1, 64), 2: (65, 104), 3: (105, 127)}, mono=True, ext=(2, 3),
             trim=dict(pre_ms=2, tail_db=-42, max_s=6.0, fade_frac=0.25, fade_min=0.3, fade_max=1.5),
             pitch=dict(start=0.15, seg=0.8), level=LEVEL,
             hand=dict(mode='gate', release=0.3, voices=24),
             why=GUITAR_WHY.replace('the layers meet', 'the B and high E strings, recorded about 20 cents flat, retuned;\n'
                                    'fingers below velocity 0.51, a light pick to 0.82, a firm pick above; the layers meet'),
             source='Meta Nylon Guitar', licence=f'{SRC}/meta-nylon-guitar/x/LICENSE',
             demo=dict(chord=[57, 60, 64], strum=[45, 52, 57, 60, 64], held=55),
             credit_short="Meta Open Sound's Meta Nylon Guitar (CC0)",
             credit='Nylon guitar: Meta Nylon Guitar, from Meta Open Sound by Meta Platforms, Inc.: '
                    'https://github.com/facebookincubator/Meta-open-sound (release meta-nylon-guitar-v1.0.0). CC0 1.0.')

FSBS_LIC = f'{SRC}/freepats-fsbs-clean/x/EGuitarFSBS-clean SFZ+FLAC-20260807/LICENSE.txt'

ELECTRIC = dict(id='electric-guitar', pack=PACK, label='Electric Guitar', category='Guitar',
                description='A clean electric guitar (a Fender, bridge pickup) through an amp and effects, in stereo: round and dark when soft, bright and ringing when harder',
                tags=['guitar', 'clean', 'pluck', 'bright', 'pop', 'rock'],
                collect=S.fsbs, select=lambda rs: takes(rs, {1: 1, 2: 2}),
                rename=lambda r: f"electric_{nn(r['note'])}_s{r['string']}_{'soft' if r['layer'] == 1 else 'hard'}_{r['rr']}",
                layers={1: (1, 72), 2: (73, 127)}, mono=False, ext=(1, 2),
                trim=dict(pre_ms=2, tail_db=-42, max_s=6.0, fade_frac=0.25, fade_min=0.3, fade_max=1.5),
                pitch=dict(start=0.15, seg=0.8), level=dict(LEVEL, steps=(0.5, 2.5)),
                hand=dict(mode='gate', release=1.1, voices=24),
                why=('Set by hand: 19 notes recorded, every third or fourth one, each playing the notes around it; two takes\n'
                     'of each hard note and one of each soft one (memory); soft notes, below velocity 0.57, are the\n'
                     'darker soft touch; it rings on 1.1 s after the key is let go, as its SFZ has it; tails cut at 6 s.'),
                source='FreePats Electric Guitar FSBS (clean)', licence=FSBS_LIC,
                demo=dict(chord=[60, 64, 67], strum=[48, 52, 55, 60, 64], held=57),
                credit_short='FreePats\' Electric Guitar FSBS clean (CC0)',
                credit='Electric guitar: FreePats, "Electric Guitar FSBS (clean)", release 2026-08-07: '
                       'https://freepats.zenvoid.org/ElectricGuitar/clean-electric-guitar.html. CC0 1.0.')

BANJO = dict(id='banjo', pack=PACK, label='Banjo', category='Guitar',
             description='A 6-string banjo (a guitar banjo, tuned like a guitar): bright, twangy plucks that die away quickly',
             tags=['guitar', 'acoustic', 'pluck', 'bright'],
             collect=S.ganjo, best_takes=2, soft_layer=dict(mult=6, lo=1500, hi=5000),
             rename=lambda r: f"banjo_{nn(r['note'])}_{r['rr']}" + ('_soft' if r.get('darken') else ''),
             layers={1: (1, 64), 2: (65, 127)}, mono=True, ext=(1, 3),
             trim=dict(pre_ms=2, tail_db=-48, max_s=3.0, fade_frac=0.2, fade_min=0.1, fade_max=0.5),
             pitch=dict(start=0.06, seg=0.5), level=dict(LEVEL, steps=(1.0, 2.5)),
             hand=dict(mode='gate', release=0.25, voices=24),
             why=('Set by hand: every recording retuned (the banjo was about a quarter tone, 50 cents, sharp); the two\n'
                  'steadiest takes of each note (the pitch of some wanders);\n'
                  'one dynamic was recorded, so soft notes (below velocity 0.51) play it through a gentle low-pass, as a\n'
                  'softer pluck has fewer high harmonics; 0.25 s release, as its SFZ has it.'),
             source='ganjo (itsclipping)', licence=f'{SRC}/ganjo/x/ganjo/LICENSE.md',
             demo=dict(chord=[55, 59, 62], strum=[40, 47, 52, 56, 59, 64], held=57, range=(40, 71)),
             credit_short='itsclipping\'s ganjo (CC0)',
             credit='Banjo: "ganjo", an SX 6-string guitar banjo recorded, edited and mapped by itsclipping: '
                    'https://github.com/sfzinstruments/ganjo (release v1.000). CC0 1.0.')

UKULELE = dict(id='ukulele', pack=PACK, label='Ukulele', category='Guitar',
               description='A tenor ukulele (a Flight Fireball): light, sweet plucks for strummed chords and melodies',
               tags=['guitar', 'acoustic', 'pluck', 'bright', 'pop'],
               collect=S.ukulele, soft_layer=dict(mult=5, lo=1800, hi=5000),
               rename=lambda r: f"ukulele_{nn(r['note'])}" + ('_soft' if r.get('darken') else ''),
               layers={1: (1, 64), 2: (65, 127)}, mono=True, ext=(2, 2),
               trim=dict(pre_ms=2, tail_db=-48, max_s=3.5, fade_frac=0.2, fade_min=0.1, fade_max=0.5),
               pitch=dict(start=0.1, seg=0.6), level=dict(LEVEL, steps=(1.0, 2.5)),
               hand=dict(mode='gate', release=0.35, voices=16),
               why=('Set by hand: 13 notes recorded, a whole tone apart, each also playing the note between; one dynamic\n'
                    'was recorded, so soft notes (below velocity 0.51) play it through a gentle low-pass, as a softer pluck\n'
                    'has fewer high harmonics; 0.35 s release, as its SFZ has it.'),
               source='FreePats Ukulele', licence=f'{SRC}/freepats-ukulele/x/Ukulele SFZ+FLAC-20260811/LICENSE.txt',
               demo=dict(chord=[60, 64, 67], strum=[67, 60, 64, 72], held=69, range=(60, 84)),
               credit_short='FreePats\' Ukulele (CC0)',
               credit='Ukulele: FreePats, "Ukulele", recorded by Mateusz Dąbrowski from a Flight Fireball tenor ukulele, '
                      'release 2026-08-11: https://freepats.zenvoid.org/GuitarFamily/ukulele.html. CC0 1.0.')

# ---------------------------------------------------------------- the 12-string, from the steel-string's recordings

TWELVE = dict(id='twelve-string-guitar', pack=PACK, label='12-String Guitar', category='Guitar',
              description='A 12-string acoustic guitar, made from the steel-string\'s recordings as a 12-string is strung: an octave string beside each low string, a second one beside the two high ones, a little out of step and tune: a shimmering strum',
              tags=['guitar', 'acoustic', 'pluck', 'bright', 'pop', 'rock'],
              source='Meta Steel Guitar (doubled)', shares='steel-string guitar\'s', licence=LIC,
              hand=dict(mode='gate', release=0.3, voices=24),
              demo=dict(chord=[55, 59, 62], strum=[43, 47, 50, 55, 59, 67], held=57),
              course=dict(octave_db=-6.0, octave_cents=3, octave_ms_choices=tuple(np.arange(5, 10.01, 0.5)), unison_db=-2.0, unison_cents=4,
                          unison_ms_choices=tuple(np.arange(3, 6.51, 0.5))),
              why=('Set by hand: no 12-string recording with a free licence exists, so this is the steel-string guitar\'s\n'
                   'recordings strung as a 12-string: each note on the E, A, D and G strings has an octave string with it (the\n'
                   'note an octave up, from the string a guitarist would play it on, 6 dB down), each note on the B and high E\n'
                   'strings a second string in unison (the same note played another time, 2 dB down); the second string sounds\n'
                   'a few ms later and a few cents sharp, as a 12-string\'s pairs never quite agree. It plays the steel-string\'s\n'
                   'files, so with both in a song they are held in memory once.'),
              credit_short="Meta Open Sound's Meta Steel Guitar (CC0), doubled",
              credit=STEEL['credit'])

def other_layer(k, kind):
    """The second string of a pair plays another take of the note: the next layer up for an octave string
    (thin, so a little brighter), the one beside it for a unison string."""
    if kind == 'octave':
        return {1: 2, 2: 3, 3: 2}[k]
    return {1: 2, 2: 1, 3: 2}[k]

def pick_delay(sdir, r, o, db, tune, choices):
    """Which of the delays (ms) the second string sounds after the first: the one whose sum with it is nearest
    the two strings' power sum over the first 400 ms, so no course comes out quieter (two strings partly
    cancelling) or louder than its neighbours. A real 12-string's pairs land at random; this keeps each key's
    level even."""
    import proc
    a, sr = proc.read(os.path.join(sdir, 'samples', STEEL['id'], r['name'] + '.wav'))
    b, _ = proc.read(os.path.join(sdir, 'samples', STEEL['id'], o['name'] + '.wav'))

    def played(x, cents):
        # as the Sampler plays it: sped up by its region's tune
        sp = 2 ** (cents / 1200)
        t = np.arange(int((len(x) - 1) / sp)) * sp
        return np.interp(t, np.arange(len(x)), x)
    a = played(a[r['pad']:, 0], r['tune'])
    b = played(b[o['pad']:, 0], tune) * 10 ** (db / 20)
    L = int(0.45 * sr)
    a = np.pad(a, (0, max(0, L - len(a))))[:L]
    la = proc.loudness(a[:, None], sr, r['onset'], 0.4)
    bb = np.pad(b, (0, max(0, L - len(b))))[:L]
    lb = proc.loudness(bb[:, None], sr, o['onset'], 0.4)
    want = 10 * np.log10(10 ** (la / 10) + 10 ** (lb / 10))
    best = None
    for ms in choices:
        d = int(round(ms * 1e-3 * sr))
        s = a + np.concatenate([np.zeros(d), b])[:L] if len(b) else a
        s = s[:L]
        ls = proc.loudness(s[:, None], sr, r['onset'], 0.4)
        if best is None or abs(ls - want) < best[0]:
            best = (abs(ls - want), ms)
    return best[1]

def build_12(sp):
    """The steel-string's regions, and with each the second string of its course (see TWELVE's why)."""
    iid = sp['id']
    print(f"== {iid}", flush=True)
    sdir = os.path.join(rec.STAGE, STEEL['id'])
    recs = json.load(open(os.path.join(sdir, 'recs.json')))
    by = {(r['note'], r['layer']): r for r in recs if r['trigger'] == 'attack'}
    c = sp['course']
    lines = [f"// {sp['label']}: made for music2 from {sp['credit_short']}.", '', '<global>',
             f"amp_veltrack={STEEL['level']['vt'] * 100:g}", f"ampeg_release={sp['hand']['release']:g}", '']
    kr = rec.key_ranges(sorted(set(n for n, _ in by)), *STEEL['ext'])
    count = collections.Counter()
    delays = collections.defaultdict(list)
    for (n, k), r in sorted(by.items()):
        lo_v, hi_v = STEEL['layers'][k]
        base = [f"lokey={kr[n][0]}", f"hikey={kr[n][1]}", f"pitch_keycenter={n}", f"lovel={lo_v}", f"hivel={hi_v}"]
        lines.append('<region> ' + ' '.join([f"sample=samples/{STEEL['id']}/{r['name']}.wav"] + base +
                                             ([f"tune={r['tune']}"] if r['tune'] else []) + [f"offset={r['pad']}"]))
        s = first_position(n)
        kind = 'octave' if s in ('LowE', 'A', 'D', 'G') else 'unison'
        k2 = other_layer(k, kind)
        o = by.get((n + 12, k2)) if kind == 'octave' else by.get((n, k2))
        if o is None:
            raise SystemExit(f"{iid}: no second string for {n} layer {k}")
        db = c[f'{kind}_db'] + (r['target'] - o['target'])
        tune = o['tune'] + c[f'{kind}_cents']
        ms = pick_delay(sdir, r, o, db, tune, c[f'{kind}_ms_choices'])
        delays[kind].append(ms)
        off = o['pad'] - int(round(ms * 1e-3 * o['sr']))
        ms = float(ms)
        root = n  # the file sounds n + 12 (octave) or n (unison) when the key is n
        lines.append('<region> ' + ' '.join([f"sample=samples/{STEEL['id']}/{o['name']}.wav", f"lokey={kr[n][0]}", f"hikey={kr[n][1]}",
                                             f"pitch_keycenter={root}", f"lovel={lo_v}", f"hivel={hi_v}", f"tune={tune}",
                                             f"volume={db:.1f}", f"offset={off}"]))
        count[kind] += 1
    sfz = os.path.join(sdir, f"{iid}.sfz")
    open(sfz, 'w').write('\n'.join(lines) + '\n')
    tmp = os.path.join(rec.IMPORTED, iid)
    shutil.rmtree(tmp, ignore_errors=True)
    cmd = [rec.M2, 'pack', 'import-sfz', sfz, tmp, '--name', f"@m2/{iid}", '--label', sp['label'], '--category', sp['category'],
           '--license', 'CC0-1.0']
    p = subprocess.run(cmd, capture_output=True, text=True)
    print('  ' + (p.stdout + p.stderr).strip().replace('\n', '\n  '))
    if p.returncode:
        raise SystemExit(f"{iid}: the import failed")
    st = json.load(open(os.path.join(sdir, 'stats.json')))
    st['import'] = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(('left out', 'changed', 'ignored'))]
    os.makedirs(os.path.join(rec.STAGE, iid), exist_ok=True)
    json.dump(st, open(os.path.join(rec.STAGE, iid, 'stats.json'), 'w'), indent=1)
    rec.install(sp, tmp, samples=False)
    print(f"  {sum(count.values())} courses: {dict(count)}; delays (ms) " + ', '.join(f"{k}: {dict(collections.Counter(v))}" for k, v in delays.items()), flush=True)

TWELVE['build'] = build_12

INSTRUMENTS = [STEEL, NYLON, ELECTRIC, TWELVE, BANJO, UKULELE]

META = dict(
    title='Guitars',
    description='Recorded guitars: steel-string, nylon, clean electric and 12-string, a 6-string banjo and a ukulele (CC0)',
    tags=['guitar', 'acoustic', 'pluck', 'clean', 'bright', 'warm'],
    authors=['Meta Open Sound (recordings)', 'FreePats (recordings)', 'itsclipping (recordings)', 'music2'],
    in_short='guitars recorded note by note, so they sound like the real instruments: a steel-string acoustic, a '
             'nylon-string classical guitar, a clean electric guitar, a 12-string made from the steel-string, a '
             '6-string banjo and a tenor ukulele. Every recording is CC0.',
    licence_file=LIC,
    body='''## How they were made

Each instrument is a generated SFZ, imported with `m2 pack import-sfz`, then set by hand. For every recording
kept: its pitch measured and its region retuned when more than 2 cents off (the nylon guitar's B and high E
strings were about 20 cents flat, the banjo about a quarter tone sharp); its start moved to its attack (the Meta
recordings have 20 to 50 ms of a pick touching the string before it, which made notes late: now under 10 ms), its
first 1.5 ms faded in, so it starts without a click; the few clicks inside recordings filled from the sound around them; its tail cut where it has fallen about 42 dB (6 s at most), the
end faded out; its level evened out across the keyboard (a smooth curve, so no note jumps out), and each velocity
layer placed so it meets the next with a step of under 2.5 dB, velocity adding the rest; 16-bit, mono where the
two channels were nearly the same (all but the electric guitar).

Velocity changes the tone as well as the level: each layer is a recording played that hard. The banjo and the
ukulele were recorded at one dynamic only, so their soft layer is the same recording through a gentle low-pass,
as a softer pluck has fewer high harmonics.

The steel-string and nylon guitars play each note on one string, the one a guitarist plays it on in first
position (Meta's own map). The 12-string is the steel-string's recordings, doubled as a 12-string is strung: it
plays the same files, so a song with both holds them once.

To strum, start a chord's notes 15 to 25 ms apart, low to high (a down-strum) or high to low (an up-strum): notes
that start together sound like a keyboard.''',
    left_out=[
        'A mandolin, a 5-string banjo and a 12-string recording: none was found with a licence that allows a pack (CC0 or CC-BY).',
        "The ukulele's chuck (a strum into damped strings): its file in the FreePats archive uses a compression filter the tools here can't read.",
        'Round robin for the Meta guitars and the ukulele: one take of each note was recorded.',
        "2 of the electric guitar's 4 takes of each hard note, and 3 of 4 soft ones (memory); the ganjo's other takes (up to 11 of a note; the two steadiest in pitch are kept).",
        'Choke groups by string (a new note on a string stopping the last one, as the Meta SFZs have it): with one fixed string for each note, a chord or an arpeggio with two notes on one string would cut its own notes.',
    ],
)
