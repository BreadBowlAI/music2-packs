"""@m2/classic-keys: harpsichord, pipe organ, upright piano (VCSL)."""
import os, re
from build import files, note_of, rr_of, vel_of

PACK = 'classic-keys'

def recs(folder, pattern=r'\.wav$', art='', trigger='attack', vel=None, extra=None):
    out = []
    for p in files(folder, pattern):
        stem = os.path.splitext(os.path.basename(p))[0]
        n = note_of(stem)
        if n is None:
            continue
        r = dict(src=p, note=n, vel=vel if vel is not None else vel_of(stem), rr=rr_of(stem), trigger=trigger, art=art)
        if extra:
            r.update(extra(stem))
        out.append(r)
    return out

ORGAN = 'Aerophones/Edge-blown Aerophones/Pipe Organ'
REN = 'Aerophones/Edge-blown Aerophones/Renaissance Organ'
HU = 'Chordophones/Zithers/Harpsichord, Unk'
HE = 'Chordophones/Zithers/Harpsichord, English'
UY = 'Chordophones/Zithers/Upright Piano, Yamaha'

ORGAN_HAND = dict(release=0.12, velocity=0.0, voices=24)
ORGAN_WHY = ('Set by hand: an organ plays every key at one loudness (velocity 0); the room\'s own\n'
             'decay plays as a release sound, so the held note itself ends in 0.12 s.')

INSTRUMENTS = [
    dict(id='harpsichord', label='Harpsichord', category='Keys',
         description='A double-manual harpsichord, every note of its five octaves recorded, with the sound of its jacks falling back as you let go',
         tags=['harpsichord', 'baroque', 'classical', 'plucked', 'keys'],
         collect=lambda: recs(f'{HU}/Sustains', vel=1) + recs(f'{HU}/Releases', vel=1, trigger='release'),
         trim=dict(lead_db=-45, tail_db=-50, max_s=5, max_fade_s=1.5),
         ext=(2, 3), peak_db=-1.0, harmonics=(1, 2, 3),
         hand=dict(release=0.15, velocity=0.25, voices=32),
         why='Set by hand: a harpsichord barely changes loudness with touch, so velocity moves the level only a\n'
             'quarter as much as a piano; its dampers stop a string in about 0.15 s once the key is up.'),
    dict(id='harpsichord-lute', label='Harpsichord (Lute Stop)', category='Keys',
         description='A harpsichord with its lute stop on: felt against the strings for a soft, short, guitar-like pluck',
         tags=['harpsichord', 'lute', 'baroque', 'plucked', 'keys'],
         collect=lambda: recs(f'{HE}/Sustains/Lute', vel=1) + recs(f'{HE}/Releases/Lute', vel=1, trigger='release'),
         trim=dict(lead_db=-45, tail_db=-50, max_s=5, max_fade_s=1.0),
         ext=(3, 3), peak_db=-1.0, harmonics=(1, 2, 3),
         hand=dict(release=0.15, velocity=0.25, voices=32),
         why='Set by hand: as the harpsichord, velocity moves the level only a quarter as much as a piano, and\n'
             'the note stops in 0.15 s once the key is up.'),
    dict(id='pipe-organ', label='Pipe Organ', category='Organ',
         description='A church pipe organ: an open principal stop, full and bright, held as long as you hold the key',
         tags=['organ', 'church', 'pipe', 'classical', 'sustained'],
         collect=lambda: recs(f'{ORGAN}/Loud', vel=1),
         loop=True, tail_release=True, keep_after=0.3, loop_args=dict(search_s=2.5),
         trim=dict(lead_db=-50, keep_end=True), tail_db=-50, ext=(9, 7), peak_db=-1.0,
         hand=dict(ORGAN_HAND), why=ORGAN_WHY),
    dict(id='pipe-organ-soft', label='Pipe Organ (Soft)', category='Organ',
         description='The same church organ on a quiet stop: soft, breathy flue pipes for hymns and pads',
         tags=['organ', 'church', 'pipe', 'soft', 'sustained'],
         collect=lambda: recs(f'{ORGAN}/Quiet', vel=1),
         loop=True, tail_release=True, keep_after=0.3, loop_args=dict(search_s=2.5),
         trim=dict(lead_db=-50, keep_end=True), tail_db=-50, ext=(9, 7), peak_db=-1.0,
         hand=dict(ORGAN_HAND), why=ORGAN_WHY),
    dict(id='chamber-organ', label='Chamber Organ', category='Organ',
         description='A small Renaissance chamber organ with all its stops out: bright, reedy and close',
         tags=['organ', 'renaissance', 'chamber', 'early music', 'sustained'],
         collect=lambda: recs(f'{REN}/Full', vel=1),
         loop=True, tail_release=True, keep_after=0.3, loop_args=dict(search_s=2.5),
         trim=dict(lead_db=-50, keep_end=True), tail_db=-50, ext=(5, 7), peak_db=-1.0,
         hand=dict(ORGAN_HAND), why=ORGAN_WHY),
    dict(id='upright-piano', label='Upright Piano', category='Keys',
         description='A Yamaha upright piano: warm and a little honky, three loudness layers, with the dampers\' sound as you let go',
         tags=['piano', 'upright', 'acoustic', 'keys'],
         collect=lambda: recs(f'{UY}/Sustains') + recs(f'{UY}/Releases', trigger='release'),
         trim=dict(lead_db=-45, tail_db=-58, max_s=7, max_fade_s=2.0), rr_max=1, harmonics=(1, 2, 3), tune_min_note=36,
         layer_db={1: 8},
         ext=(3, 4), peak_db=-1.0,
         hand=dict(release=0.35, velocity=0.5, voices=32),
         why='Set by hand: the three layers already get louder and brighter; velocity adds half again inside\n'
             'each layer, so the steps between them are smooth. Its dampers stop a note in about 0.35 s.'),
]
for _sp in INSTRUMENTS:
    _sp.setdefault('pack', PACK)

for _sp in INSTRUMENTS:
    _sp.setdefault('source', 'VCSL')

META = dict(
    title='Classic Keys',
    description='Harpsichord, pipe organ and upright piano, recorded (VCSL, CC0)',
    tags=['keys', 'piano', 'organ', 'classical', 'acoustic', 'vintage'],
    authors=['Versilian Studios (recordings)', 'music2'],
    in_short='recorded keyboard instruments from before the electric age: harpsichords, a church pipe organ, '
             'a chamber organ and an upright piano, from the Versilian Community Sample Library (CC0).',
    body="## Choices\n\n- **Harpsichord:** of VCSL's five harpsichords, the one recorded on every note of its five octaves (FF to f3, 61 notes), with the sound of each jack falling back, and the quietest noise floor (-107 dB under its notes). Its lute stop is the English (Zuckermann) one's: a different, softer colour.\n- **Organs:** each recording looped in its steady part (the loop's end crossfaded into what comes before its start, so it holds without a click), and the room's own decay after the key was let go plays as a release sound.\n- **Upright piano:** the Yamaha, not the Knight: the Knight's recordings hiss (noise 60 dB under the notes, against 92 dB) and spread ±10 cents, and take twice the memory. One take of its two kept. Its lowest notes are left as tuned (a piano's bass is stretched; there the measure is unsure).\n- Every other recording was measured and tuned to within 5 cents of its note; silence before each trimmed (the attack kept); notes cut where they fall 54-60 dB under their peak, the harpsichords at 5 s and the piano at 7 s (faded); 16-bit.",
    credits='Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, '
            'CC0 1.0 (github.com/sgossner/VCSL). The pipe organ was sampled by Simon Dalzell of Ivy Audio '
            '(VCSL credits him and Versilian Studios). Cut, tuned, looped and mapped for music2 with '
            '`m2 pack import-sfz`.',
    left_out=["Harpsichords: the Flemish (38 notes, noisier), French (28 notes, noise 76 dB under), Italian (32 notes) and the English one's normal stop: the one kept is better sampled and sounds alike.", "Pipe organ: its pedal stops (11 notes each, under the manuals) and its blower noise; the Renaissance organ's 4' and 8' stops (its full stop is the chamber organ).", "Upright piano, Knight: noisy and twice the memory (see above); the Yamaha's second take of each note and its pedal noises.", "TX81Z FM piano, clavisynth and piano: music2's own FM synth (@m2/synths) makes these sounds live with every knob; recordings would add memory and no new colour."],
)
