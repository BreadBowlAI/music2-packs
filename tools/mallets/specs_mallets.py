"""@m2/mallets: what each instrument is made from and how it plays (read by build.py, pack.py, demo.py).

Each collect() returns the recordings as dicts: src (path), named (the MIDI note its file names), layer (a token
of `layers`, soft to loud), take (1, 2, ...); a release sound has trigger='release' and a name. `shift` is how far
the sounding note is from the named one (measured: tools/measure.py). Keys are the real instrument's range, a few
notes wider where a recording is near, so a part written a little outside still plays.
"""
import glob
import os
import re

VCSL = '/home/jerry/m2-runs/instruments/world/src/vcsl/Idiophones/Struck Idiophones'
WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELESTA = os.path.join(WORK, 'src', 'celesta')  # tools/sf2extract.py's copy of the SF2's samples
PAN = ('/home/jerry/m2-runs/instruments/inst2/sources/jlearman-steeldrum/x/'
       'jlearman.SteelDrum-dc15a36ad69a43b0d240fcbd0cc78fbc61b2b47e')

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(name):
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d)', name)
    return NOTE[m.group(1).upper()] + {'#': 1, 'b': -1, '': 0}[m.group(2)] + 12 * (int(m.group(3)) + 1)


def grab(folder, rx, layer, take=lambda m: 1):
    out = []
    for p in sorted(glob.glob(os.path.join(folder, '*.wav'))):
        m = re.search(rx, os.path.basename(p))
        if m:
            out.append(dict(src=p, named=midi(m.group('note')), layer=layer(m), take=take(m)))
    return out


def pan():
    """jSteelDrum as its maker mapped it (jSteelDrum-noxfade.sfz): five velocity zones, and for each zone and note
    the recordings he chose (the lower octave's newer ones, `jsdb_`, for zones 1 to 4; the upper octave uses its
    third layer for zones 3 and 4). His takes are random; here they play in turn."""
    txt = open(os.path.join(PAN, 'jSteelDrum-noxfade.sfz')).read()
    out = []
    for z, g in enumerate(re.split(r'<group>', txt)[1:]):
        for line in re.findall(r'<region>([^\n<]*)', g):
            s = re.search(r'sample=(\S+)', line).group(1)
            key = re.search(r'pitch_keycenter=(\S+)', line) or re.search(r'\bkey=(\S+)', line)
            n = midi(key.group(1))
            m = re.search(r'-(\d)\.flac$', s)
            out.append(dict(src=os.path.join(PAN, 'flac', s), named=n, layer=f'zone{z + 1}',
                            take=int(m.group(1)) if m else 0, file=s))
    # takes numbered 1.. in each zone and note, in the maker's order (take 0, the file without a number, last)
    by = {}
    for r in out:
        by.setdefault((r['layer'], r['named']), []).append(r)
    for rs in by.values():
        rs.sort(key=lambda r: (r['take'] == 0, r['take']))
        for i, r in enumerate(rs):
            r['take'] = i + 1
    return out


VCSL_CREDIT = ['Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, CC0 1.0',
               '(https://github.com/sgossner/VCSL).']
MALLETS_WHY = ('Set by hand: a bar rings until it stops, whatever the note\'s length (one-shot), as a {what} is played;\n'
               '{layers}, and velocity adds {vel} again inside each.')

INSTRUMENTS = [
    dict(id='marimba', label='Marimba', pack='mallets',
         description='A concert marimba: warm wooden bars over resonating tubes, five octaves, played soft, medium and loud',
         tags=['perc', 'warm', 'orchestral', 'acoustic'],
         collect=lambda: grab(f'{VCSL}/Marimba', r'_(?P<note>[A-G]#?\d)_(?P<l>soft|med|loud)_01\.wav$', lambda m: m.group('l')),
         layers=['soft', 'med', 'loud'], shift=12, keys=(36, 98), mode='oneshot', velocity=0.6, voices=32,
         cap=5.0, cap_fade=1.0, credit=VCSL_CREDIT + ['Marimba, outrigger mallets: 10 notes, 3 velocity layers.'],
         why=MALLETS_WHY.format(what='marimba', layers='three layers (soft, medium, loud: the harder, the brighter)', vel='60%')
         + '\nC2 to E2 are F2 played lower: the recordings start at F2.'),
    dict(id='xylophone', label='Xylophone', pack='mallets',
         description='A concert xylophone with medium mallets: bright, dry wooden notes, soft and loud',
         tags=['perc', 'bright', 'orchestral', 'acoustic'],
         collect=lambda: grab(f'{VCSL}/Xylophone/Medium Mallets', r'Xylo_Medium_(?P<note>[A-G]#?\d)_(?P<l>pp|ff)_01_far\.wav$',
                              lambda m: m.group('l')),
         layers=['pp', 'ff'], shift=12, keys=(64, 110), mode='oneshot', velocity=0.7, voices=32,
         cap=3.0, cap_fade=0.8, credit=VCSL_CREDIT + ['Xylophone, medium mallets: 8 notes, 2 velocity layers (pp, ff).'],
         why=MALLETS_WHY.format(what='xylophone', layers='two layers (pp, ff: the harder, the brighter)', vel='70%')
         + '\nRecorded about 15 cents sharp (an orchestra\'s A = 444 Hz): every bar is tuned to A = 440.'),
    dict(id='vibraphone', label='Vibraphone', pack='mallets',
         description='A vibraphone, motor off: soft mallets when played softly, hard mallets when played hard; '
                     'the bars ring while a note is held and fade over 1.2 s when it ends, like lifting the damper pedal',
         tags=['jazz', 'bells', 'perc', 'warm', 'acoustic'],
         collect=lambda: grab(f'{VCSL}/Vibraphone/Soft Mallets', r'Vibes_soft_(?P<note>[A-G]#?\d)_v(?P<v>[12])_rr\d_Main\.wav$',
                              lambda m: f"soft-v{m.group('v')}")
         + grab(f'{VCSL}/Vibraphone/Hard Mallets', r'Vibes_hard_(?P<note>[A-G]#?\d)_v(?P<v>[23])_rr\d_Main\.wav$',
                lambda m: f"hard-v{m.group('v')}"),
         layers=['soft-v1', 'soft-v2', 'hard-v2', 'hard-v3'], shift=12, keys=(50, 91), mode='gate', release=1.2,
         velocity=0.5, voices=32, cap=7.0, cap_fade=2.0,
         credit=VCSL_CREDIT + ['Vibraphone, motor off: 11 notes; soft mallets at 2 dynamics and hard mallets at 2 dynamics.'],
         why='Set by hand: a bar rings as long as the note is held (or the sustain pedal), then fades over 1.2 s, as\n'
             'when a player lifts the damper pedal a little late; four layers, soft mallets soft to hard mallets hard\n'
             '(the harder, the brighter), and velocity adds half again inside each. Recorded with the motor off: no\n'
             'vibrato (a tremolo effect after it gives one). A note rings 7 s at most (the last 2 s fading).'),
    dict(id='glockenspiel', label='Glockenspiel', pack='mallets',
         description='An orchestral glockenspiel: small steel bars, bright as bells, played soft, medium and loud; '
                     'it plays where it sounds, high up (G5 to C8)',
         tags=['bells', 'bright', 'orchestral', 'cinematic', 'acoustic'],
         collect=lambda: grab(f'{VCSL}/Glockenspiel', r'glock_(?P<l>soft|medium|loud)_(?P<note>[A-G]#?\d)_0(?P<t>\d)\.wav$',
                              lambda m: m.group('l')),
         layers=['soft', 'medium', 'loud'], shift=12, keys=(76, 110), mode='oneshot', velocity=0.6, voices=32,
         cap=6.0, cap_fade=1.5, credit=VCSL_CREDIT + ['Glockenspiel: 6 notes, 3 velocity layers.'],
         why=MALLETS_WHY.format(what='glockenspiel', layers='three layers (soft, medium, loud: the harder, the brighter)',
                                vel='60%')
         + '\nIt sounds two octaves above its written notes; here it plays where it sounds. Every bar is\n'
           'tuned to A = 440 (recorded 8 to 24 cents sharp, more at the top).'),
    dict(id='tubular-bells', label='Tubular Bells', pack='mallets',
         description='Orchestral tubular bells (chimes): church-bell tones that ring for seconds, soft and loud',
         tags=['bells', 'orchestral', 'cinematic', 'classical', 'acoustic'],
         collect=lambda: grab(f'{VCSL}/Tubular Bells 2', r'^TB_hit_(?P<note>[A-G]#?\d)_v(?P<v>[24])_(?P<t>\d)\.wav$',
                              lambda m: f"v{m.group('v')}"),
         layers=['v2', 'v4'], shift=0, pitch='chime', keys=(58, 79), mode='gate', release=2.5, velocity=0.7,
         voices=16, cap=10.0, cap_fade=3.0, tail_db=60,
         credit=VCSL_CREDIT + ['Tubular Bells 2: 11 notes C4 to F5, 2 velocity layers.'],
         why='Set by hand: a bell rings as long as the note is held, then 2.5 s more, as when the player lets the damper\n'
             'pedal up; two layers (soft, loud: the harder, the brighter), and velocity adds 70% again inside each.\n'
             'A bell\'s pitch is its strike note, an octave under its 4th partial: C4 here sounds C4. Black keys are the\n'
             'white bells next to them, a semitone away. A note rings 10 s at most (the last 3 s fading).'),
    dict(id='celesta', label='Celesta', pack='mallets',
         description='A celesta: small hammers on steel plates over wooden resonators, the sugar-plum-fairy sound; '
                     'a note rings while held and is damped when it ends, as the celesta\'s pedal does',
         tags=['bells', 'classical', 'orchestral', 'cinematic', 'soft'],
         collect=lambda: [dict(src=p, named=midi(re.match(r'([A-G]#?\d)_rr1\.wav$', os.path.basename(p)).group(1)),
                               layer='one', take=1)
                          for p in sorted(glob.glob(f'{CELESTA}/*_rr1.wav')) if re.match(r'[A-G]#?\d_rr1\.wav$', os.path.basename(p))]
         + [dict(src=f'{CELESTA}/keyRelease_rr1.wav', named=0, layer='one', take=1, trigger='release', name='key-up')],
         layers=['one'], shift=0, keys=(57, 108), mode='gate', release=0.4, velocity=0.75, voices=32, release_db=-36.0,
         cap=6.0, cap_fade=1.5,
         credit=['Recordings: "A Sampled Celesta" by Neil Bickford, CC0 1.0 (https://gitlab.com/echoparallax/a-sampled-celesta),',
                 'its tuned, denoised mix: a Mustel celesta, 48 notes C4 to C8 (F5 chimes on the real one: F#5 plays it).'],
         why='Set by hand: a note rings while it is held and is damped over 0.4 s when it ends, as the celesta\'s felt\n'
             'dampers do (its sustain pedal is a MIDI sustain pedal here); its key coming up knocks softly, 36 dB under\n'
             'a note, as its maker set it. One layer: velocity changes only the level (75%). F5 is F#5 played a\n'
             'semitone down (the real F5 has a fault, a chime, so its maker left it out). A3 to B3 are C4 played lower.'),
    dict(id='steel-pan', label='Steel Pan', pack='mallets',
         description='A Trinidad tenor steel pan (steel drum): bright, singing notes from soft to hard, the calypso sound',
         tags=['perc', 'world', 'bright', 'acoustic', 'pop'],
         collect=pan, layers=['zone1', 'zone2', 'zone3', 'zone4', 'zone5'], vel_splits=[40, 64, 88, 112], shift=0,
         keys=(57, 88), mode='oneshot', velocity=0.5, voices=32, cap=3.0, cap_fade=0.5, max_takes=2,
         credit=['Recordings: jSteelDrum v2 by Jeff Learman, The Unlicense (public domain)',
                 '(https://github.com/sfzinstruments/jlearman.SteelDrum): a hand-made Trinidad tenor pan, 24 notes C4 to B5,',
                 'five velocity zones as its maker mapped them, 2 takes each here.'],
         why='Set by hand: a note rings until it stops (one-shot), as a pan is played; five layers, as its maker\n'
             'mapped them (velocity 1-40, 41-64, 65-88, 89-112, 113-127: the harder, the brighter), and velocity adds\n'
             'half again inside each; two takes of each, played in turn. C6 to E6 are B5 played higher (its maker\n'
             'left out the pan\'s innermost notes), A3 to B3 are C4 played lower.'),
]
