"""@m2/world: plucked, struck and blown instruments from around the world, and a hand percussion kit (VCSL)."""
import collections, os, re
from build import files, note_of, rr_of, vel_of, DYN

PACK = 'world'

def recs(folder, pattern=r'\.wav$', art='', trigger='attack', vel=None, velfn=None, take_rr=False):
    """Recordings named by note. take_rr: the file names' take numbers aren't round robins; notes
    recorded more than once (two tines tuned alike) become takes 1, 2 … instead."""
    out = []
    for p in files(folder, pattern):
        stem = os.path.splitext(os.path.basename(p))[0]
        n = note_of(stem)
        if n is None:
            continue
        v = vel if vel is not None else (velfn(stem) if velfn else vel_of(stem))
        out.append(dict(src=p, note=n, vel=v, rr=rr_of(stem), trigger=trigger, art=art))
    if take_rr:
        seen = collections.Counter()
        for r in sorted(out, key=lambda r: r['src']):
            seen[(r['note'], r['vel'], r['trigger'])] += 1
            r['rr'] = seen[(r['note'], r['vel'], r['trigger'])]
    return out

def kit(pieces):
    """Unpitched pieces at fixed keys: [(key, folder, file pattern, name)] -> recordings; each
    piece's velocity layers from the file names (vN, vlN or a dynamic), takes from rrN."""
    out = []
    for key, folder, pat, name in pieces:
        fs = files(folder, pat)
        if not fs:
            raise SystemExit(f'kit: nothing for {name} ({folder} {pat})')
        for p in fs:
            stem = os.path.splitext(os.path.basename(p))[0]
            out.append(dict(src=p, note=key, keys=(key, key), root=key, vel=vel_of(stem, strip=True), rr=rr_of(stem),
                            trigger='attack', art=name))
    # takes numbered 1.. within each piece and layer
    seen = collections.Counter()
    for r in sorted(out, key=lambda r: (r['art'], r['vel'], r['rr'], r['src'])):
        seen[(r['art'], r['vel'])] += 1
        r['rr'] = seen[(r['art'], r['vel'])]
    return out

PL = 'Idiophones/Plucked Idiophones'
ST = 'Idiophones/Struck Idiophones'
MB = 'Membranophones/Struck Membranophones'
HC = 'Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C'
H64 = 'Aerophones/Free Aerophones/Harmonica-Hohner-Super64'
OC = 'Aerophones/Edge-blown Aerophones/Ocarina, Typical'

harm_c_vel = lambda s: 1 if '_Soft_' in s else 2
harm_64_vel = lambda s: 2 if '_Accented_' in s else 1

WIND_WHY = ('Set by hand: held as long as you hold the key (a loop in the steady part of each recording);\n'
            'the recording\'s own end plays as you let go, so the held note itself fades in 0.1 s.')

INSTRUMENTS = [
    dict(id='kalimba', label='Kalimba', category='World',
         description='A Tanzanian kalimba (thumb piano): 27 metal tines, soft bell-like plucks that ring',
         tags=['kalimba', 'thumb piano', 'africa', 'plucked', 'bell'],
         collect=lambda: recs(f'{PL}/Kalimba, Tanzania', vel=1, take_rr=True),
         trim=dict(lead_db=-18, pre_ms=5, fade_in_ms=3, tail_db=-60, max_s=5, max_fade_s=1.0), ext=(3, 4), pitch_tol=100, relabel=True, harmonics=(1,),
         oneshot=True, hand=dict(velocity=0.8, voices=24),
         why='Set by hand: a tine rings until it stops, whatever the key does (one-shot); one layer, so\n'
             'velocity sets most of the level.'),
    dict(id='mbira', label='Mbira', category='World',
         description='A Zimbabwean mbira dzaVadzimu (tuned to Nyamaropa): 24 tines with a buzzing shimmer, retuned to the piano\'s notes',
         tags=['mbira', 'thumb piano', 'zimbabwe', 'africa', 'plucked'],
         collect=lambda: recs(f'{PL}/Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B', vel=1, take_rr=True),
         trim=dict(lead_db=-18, pre_ms=5, fade_in_ms=3, tail_db=-60, max_s=5, max_fade_s=1.0), ext=(3, 4), pitch_tol=100, relabel=True, harmonics=(1,),
         oneshot=True, hand=dict(velocity=0.8, voices=24),
         why='Set by hand: a tine rings until it stops (one-shot); one layer, so velocity sets most of the level.'),
    dict(id='balafon', label='Balafon', category='World',
         description='A West African balafon: wooden bars over gourds that buzz, played with traditional mallets',
         tags=['balafon', 'xylophone', 'africa', 'mallet', 'wood'],
         collect=lambda: recs(f'{ST}/Balafon/Traditional Mallet'),
         trim=dict(lead_db=-45, tail_db=-60), ext=(4, 5), pitch_tol=50, harmonics=(1,),
         oneshot=True, hand=dict(velocity=0.5, voices=24),
         why='Set by hand: a bar rings until it stops (one-shot); its three layers get louder and harder,\n'
             'velocity adds half again inside each.'),
    dict(id='dan-tranh', label='Dan Tranh', category='World',
         description='A Vietnamese dan tranh (16-string zither): bright plucked notes that ring, three loudness layers',
         tags=['dan tranh', 'zither', 'vietnam', 'asia', 'plucked'],
         collect=lambda: recs('Chordophones/Zithers/Dan Tranh/Normal'),
         trim=dict(lead_db=-18, pre_ms=5, fade_in_ms=3, tail_db=-58, max_s=6, max_fade_s=1.5), ext=(3, 4), pitch_start=-0.5, pitch_len=1.0, harmonics=(1, 2), pitch_tol=60,
         hand=dict(release=1.2, velocity=0.5, voices=24),
         why='Set by hand: a string rings on when let go unless damped; 1.2 s lets it ring a little, as a\n'
             'player\'s hand would. Three layers; velocity adds half again inside each.'),
    dict(id='harmonica', label='Harmonica', category='World',
         description='A Hohner Special 20 blues harp in C: reedy, held as long as you hold the key; soft and normal breath',
         tags=['harmonica', 'blues harp', 'blues', 'folk', 'reed', 'sustained'],
         collect=lambda: recs(f'{HC}/Sustains/Soft', velfn=harm_c_vel) + recs(f'{HC}/Sustains/Normal', velfn=harm_c_vel)
                         + recs(f'{HC}/Releases/Soft', velfn=harm_c_vel, trigger='release')
                         + recs(f'{HC}/Releases/Normal', velfn=harm_c_vel, trigger='release'),
         loop=True, keep_after=0.3, loop_args=dict(search_s=2.5, min_len_s=0.3),
         trim=dict(lead_db=-50, tail_db=-60), ext=(5, 5),
         hand=dict(release=0.1, velocity=0.4, voices=12), why=WIND_WHY,
         trim_release=dict(lead_db=-90), release_fade_in=0.1),
    dict(id='chromatic-harmonica', label='Chromatic Harmonica', category='World',
         description='A Hohner Super 64 chromatic harmonica: every note over four octaves, sweet and held; normal and accented breath',
         tags=['harmonica', 'chromatic', 'jazz', 'reed', 'sustained'],
         collect=lambda: recs(f'{H64}/Sustains/Normal', velfn=harm_64_vel) + recs(f'{H64}/Sustains/Accented', velfn=harm_64_vel)
                         + recs(f'{H64}/Releases/Normal', velfn=harm_64_vel, trigger='release')
                         + recs(f'{H64}/Releases/Accented', velfn=harm_64_vel, trigger='release'),
         loop=True, keep_after=0.3, loop_args=dict(search_s=2.5, min_len_s=0.3),
         trim=dict(lead_db=-50, tail_db=-60), ext=(3, 5),
         hand=dict(release=0.1, velocity=0.4, voices=12), why=WIND_WHY,
         trim_release=dict(lead_db=-90), release_fade_in=0.1),
    dict(id='ocarina', label='Ocarina', category='World',
         description='A clay ocarina: a pure, round, breathy whistle, held as long as you hold the key',
         tags=['ocarina', 'flute', 'clay', 'wind', 'sustained'],
         collect=lambda: recs(f'{OC}/Sustains/Sus', vel=1) + recs(f'{OC}/Releases/Sus', vel=1, trigger='release'),
         loop=True, keep_after=0.3, loop_args=dict(search_s=2.5, min_len_s=0.3),
         trim=dict(lead_db=-50, tail_db=-60), ext=(5, 5),
         hand=dict(release=0.1, velocity=0.7, voices=8), why=WIND_WHY,
         trim_release=dict(lead_db=-90), release_fade_in=0.1),
    dict(id='didgeridoo', label='Didgeridoo', category='World',
         description='A didgeridoo drone: hold a key for the drone, three breathing patterns taking turns; its own note is C#2',
         tags=['didgeridoo', 'drone', 'australia', 'wind', 'sustained'],
         collect=lambda: [dict(r, note=37) for r in recs_any('Aerophones/Lip Aerophones/Didgeridoo', r'Sus\d')],
         octave=0, pitch_tol=60, loop=True, keep_after=0.4, loop_args=dict(search_s=6, min_len_s=2.0, max_len_s=6.0),
         trim=dict(lead_db=-50, tail_db=-60), ext=(5, 5), drone=True,
         hand=dict(release=0.4, velocity=0.6, voices=4),
         why='Set by hand: the drones loop while held and fade in 0.4 s when let go; its three recordings\n'
             'take turns.'),
    dict(id='strumstick', label='Strumstick', category='World',
         description='A strumstick (a three-string dulcimer you hold like a guitar): bright, folky picked notes in three layers',
         tags=['strumstick', 'dulcimer', 'folk', 'plucked', 'string'],
         collect=lambda: recs('Chordophones/Composite Chordophones/Strumstick/Finger'),
         trim=dict(lead_db=-45, tail_db=-54, max_s=3.5, max_fade_s=1.2), ext=(4, 5), harmonics=(1, 2),
         hand=dict(release=0.6, velocity=0.5, voices=24),
         why='Set by hand: the string rings on for 0.6 s after the key is let go, as a lifted finger damps\n'
             'it; three layers, and velocity adds half again inside each.'),
    dict(id='folk-harp', label='Folk Harp', category='World',
         description='A small folk (Celtic) harp: warm plucked strings over five octaves that ring on',
         tags=['harp', 'celtic', 'folk', 'plucked', 'string'],
         collect=lambda: recs('Chordophones/Composite Chordophones/Folk Harp'),
         trim=dict(lead_db=-45, tail_db=-54, max_s=4, max_fade_s=1.5), ext=(2, 4), harmonics=(1, 2),
         hand=dict(release=1.5, velocity=0.5, voices=32),
         why='Set by hand: harp strings ring on; a let-go key fades over 1.5 s, as a harpist damps by hand.\n'
             'Two layers; velocity adds half again inside each.'),
    dict(id='hand-chimes', label='Hand Chimes', category='World',
         description='Hand chimes: pure, soft bell tones that ring for seconds',
         tags=['chimes', 'bells', 'handbells', 'church', 'bell'],
         collect=lambda: recs(f'{ST}/Hand Chimes', vel=1),
         trim=dict(lead_db=-45, tail_db=-56, max_s=5, max_fade_s=1.5), ext=(4, 5), pitch_tol=50, harmonics=(1,),
         hand=dict(release=2.0, velocity=0.8, voices=24),
         why='Set by hand: the chime rings on for 2 s after you let go, then is damped against the body, as\n'
             'ringers do. One layer, so velocity sets most of the level.'),
    dict(id='bowed-psaltery', label='Bowed Psaltery', category='World',
         description='A bowed psaltery: a triangle of strings played with a bow, an airy, glassy held tone',
         tags=['psaltery', 'bowed', 'folk', 'medieval', 'sustained'],
         collect=lambda: recs('Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow', vel=1),
         loop=True, keep_after=0.6, loop_args=dict(search_s=4, min_len_s=0.6),
         trim=dict(lead_db=-50, tail_db=-60), ext=(5, 5),
         hand=dict(attack=0.05, release=0.6, velocity=0.6, voices=8),
         why='Set by hand: held while the key is held (looped), and let ring for 0.6 s as the bow leaves.'),
]

def recs_any(folder, pattern):
    out = []
    for p in files(folder, pattern):
        stem = os.path.splitext(os.path.basename(p))[0]
        out.append(dict(src=p, note=60, vel=1, rr=1, trigger='attack', art=''))
    for i, r in enumerate(out):
        r['rr'] = i + 1
    return out

# The hand percussion kit, on General MIDI's keys where it has one for the piece.
KIT = [
    (36, f'{ST}/Cajon', r'hit1_', 'Cajon (bass)'),
    (38, f'{ST}/Cajon', r'hit2_', 'Cajon (slap)'),
    (40, f'{ST}/Cajon', r'hit3_', 'Cajon (tone)'),
    (41, f'{MB}/Frame Drum', r'HDrumL_Hit_', 'Frame drum (large)'),
    (43, f'{MB}/Frame Drum', r'HDrumS_Hit_', 'Frame drum (small)'),
    (45, f'{MB}/Frame Drum', r'HDrumL_HitMuted_', 'Frame drum (large, muted)'),
    (47, f'{MB}/Frame Drum', r'HDrumS_HitMuted_', 'Frame drum (small, muted)'),
    (48, f'{MB}/Darbuka', r'Darbuka_1_', 'Darbuka 1'),
    (50, f'{MB}/Darbuka', r'Darbuka_2_', 'Darbuka 2'),
    (52, f'{MB}/Darbuka', r'Darbuka_3_', 'Darbuka 3'),
    (53, f'{MB}/Darbuka', r'Darbuka_4_', 'Darbuka 4'),
    (54, f'{ST}/Tambourine 1', r'Tamb1_Hit_', 'Tambourine'),
    (55, f'{MB}/Darbuka', r'Darbuka_5_', 'Darbuka 5'),
    (56, f'{ST}/Cowbells', r'Cowbell1_Hit_', 'Cowbell'),
    (57, f'{ST}/Cowbells', r'Cowbell1_Muted_', 'Cowbell (muted)'),
    (58, f'{ST}/Vibraslap', r'vibraslap_rr[12]', 'Vibraslap'),
    (60, f'{MB}/Bongos', r'BongoH_Hit1_', 'Bongo (high)'),
    (61, f'{MB}/Bongos', r'BongoL_Hit1_', 'Bongo (low)'),
    (62, f'{MB}/Conga', r'^Conga_HitFM_', 'Conga (muted)'),
    (63, f'{MB}/Conga', r'^Conga_HitN_', 'Conga (open)'),
    (64, f'{MB}/Conga', r'^Tumba_HitN_', 'Tumba (low conga)'),
    (65, f'{MB}/Conga', r'^Quinto_HitN_', 'Quinto (high conga)'),
    (66, f'{MB}/Conga', r'^Quinto_HitFM1_', 'Quinto (muted)'),
    (67, f'{ST}/Agogo Bells', r'^Agogo_High_', 'Agogo (high)'),
    (68, f'{ST}/Agogo Bells', r'^Agogo_Low_', 'Agogo (low)'),
    (69, f'{ST}/Cabasa', r'Cabasa1_Hit_', 'Cabasa'),
    (70, f'{ST}/Shaker, Large', r'LShaker_Hit_', 'Shaker (hit)'),
    (71, f'{MB}/Bongos', r'BongoH_HitMuted1_', 'Bongo (high, muted)'),
    (72, f'{MB}/Bongos', r'BongoL_HitMuted2_', 'Bongo (low, muted)'),
    (73, f'{ST}/Guiro', r'^Guiro_Hit_', 'Guiro (short)'),
    (74, f'{ST}/Guiro', r'^Guiro_Slow_', 'Guiro (long)'),
    (75, f'{ST}/Claves', r'^Claves1_Hit_', 'Claves'),
    (76, f'{ST}/Woodblock', r'wood_click_(pp|f)_', 'Woodblock'),
    (77, f'{ST}/Slit Drum', r'LogDrumLo_', 'Slit drum (low)'),
    (78, f'{ST}/Slit Drum', r'LogDrumHi_', 'Slit drum (high)'),
    (79, f'{ST}/Tambourine 1', r'Tamb1_Shake_', 'Tambourine (shake)'),
    (82, f'{ST}/Shaker, Large', r'LShaker_Shake1D_', 'Shaker'),
    (83, f'{ST}/Sleigh Bells', r'Sleighbells_Hit_', 'Sleigh bells'),
    (84, f'{ST}/Bell Tree/Stroke', r'BellTree_Stroke_(1|3)_', 'Bell tree'),
    (85, f'{ST}/Finger Cymbals', r'Fing_Cymb', 'Finger cymbals'),
    (86, f'{ST}/Hand Bells, Nepalese', r'HB_1', 'Nepalese hand bell'),
]

INSTRUMENTS.append(dict(
    id='hand-percussion', label='Hand Percussion', category='World', pitched=False, fixed_keys=True,
    description='A hand percussion kit: cajon, frame drums, darbuka, bongos, congas, agogo, shakers, guiro and more, on General MIDI\'s keys',
    tags=['percussion', 'kit', 'latin', 'world', 'hand drums', 'congas', 'bongos'],
    collect=lambda: kit(KIT),
    trim=dict(lead_db=-40, pre_ms=2, tail_db=-60, max_s=3, max_fade_s=1.0),
    oneshot=True, peak_db=-1.0,
    hand=dict(velocity=0.6, voices=32), tail_beats=8,
    why='Set by hand: each hit plays to its end (one-shot); pieces with layers get louder and harder, and\n'
        'velocity adds 60% again. Keys: see the pack\'s README.'))

for _sp in INSTRUMENTS:
    _sp.setdefault('pack', PACK)
    _sp.setdefault('source', 'VCSL')
    _sp.setdefault('tune_over', 5)

KIT_TABLE = '\n'.join(f"| {k} | {name} |" for k, _, _, name in KIT)

META = dict(
    title='World',
    description='Kalimba, mbira, balafon, dan tranh, harmonicas, ocarina, didgeridoo, strumstick, folk harp, hand chimes, bowed psaltery and hand percussion, recorded (VCSL, CC0)',
    tags=['world', 'pluck', 'perc', 'drums', 'acoustic', 'bells'],
    authors=['Versilian Studios (recordings)', 'music2'],
    in_short='recorded instruments from around the world, from the Versilian Community Sample Library (CC0): thumb '
             'pianos, a balafon, a Vietnamese zither, harmonicas, an ocarina, a didgeridoo, folk strings, chimes '
             'and a hand percussion kit.',
    body=f'''## Tuning

The mbira, kalimba and balafon are tuned by their makers to their own scales, not to the piano's. Each recording
was measured and its region tuned to the nearest piano note, so they play in tune with everything else.

## The hand percussion kit's keys

| Key | Piece |
|---|---|
{KIT_TABLE}''',
    credits='Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, '
            'CC0 1.0 (github.com/sgossner/VCSL). Cut, tuned, looped and mapped for music2 with `m2 pack import-sfz`.',
    left_out=['Kalimba from Kenya (15 tines; the Tanzanian one has 27), the Mavembe and Nyunga Nyunga mbiras (one mbira kept).', "Harmonica in F and both harmonicas' vibrato playing; the small ocarina, and the ocarina's vibrato.", "Dan tranh vibrato, tremolo, glides and effects; the psaltery plucked and spiccato; the balafon's soft and hard mallets (traditional kept).", 'Didgeridoo phrases, barks and taps: they play to their end, the drones only while held, and a Sampler has one mode for all its sounds.', 'Wine glasses (4 notes), ocean drum, flexatone, ratchet, mark trees, single bell-tree notes, rolls and the older ("Legacy") percussion recordings.'],
)
