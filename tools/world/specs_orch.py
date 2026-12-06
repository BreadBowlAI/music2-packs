"""@m2/orchestral-extras: VCSL's tenor sax, recorders, mallets, bells, gong, triangle and cymbal, to complete the
orchestral packs made from VSCO 2."""
import collections, os, re
from build import files, note_of, rr_of, vel_of, DYN
from specs_world import recs, kit

PACK = 'orchestral-extras'
SAX = 'Aerophones/Reed Aerophones/Tenor Saxophone'
REC = 'Aerophones/Edge-blown Aerophones/Baroque {} Recorder/Sustain'
ST = 'Idiophones/Struck Idiophones'

def recorders():
    out = []
    for i, name in enumerate(['Bass', 'Tenor', 'Alto', 'Soprano']):
        out += recs(REC.format(name), vel=1, art='')
        for r in out[-len(files(REC.format(name))):]:
            r['which'] = i
    return out

def consort(rs):
    """Each note from the lowest recorder below the next one's lowest note: bass, tenor, alto, then soprano."""
    low = collections.defaultdict(lambda: 999)
    for r in rs:
        low[r['which']] = min(low[r['which']], r['note'])
    keep = [r for r in rs if r['which'] == 3 or r['note'] < low[r['which'] + 1]]
    print('  recorders: ' + ', '.join(f"{n} from {min(r['note'] for r in keep if r['which'] == i)}"
                                     for i, n in enumerate(['bass', 'tenor', 'alto', 'soprano'])
                                     if any(r['which'] == i for r in keep)))
    return keep

vibes_vel = lambda s: {'soft_v1': 1, 'soft_v2': 2, 'hard_v3': 3}.get(re.search(r'(soft|hard)_[A-G]#?\d_v(\d)', s).expand(r'\1_v\2'), 0)
sax_var = lambda s: 1

WIND_WHY = ('Set by hand: held as long as you hold the key (a loop in the steady part of each recording),\n'
            'and let go over {r} s, as the player stops the breath.')

INSTRUMENTS = [
    dict(id='tenor-sax', label='Tenor Sax', category='Woodwinds',
         description='A tenor saxophone, straight tone: warm and breathy when soft, edgy when hard, held as long as you hold the key',
         tags=['saxophone', 'sax', 'tenor', 'jazz', 'woodwind', 'sustained'],
         collect=lambda: recs(f'{SAX}/Non-Vibrato'),
         loop=True, keep_after=0.25, loop_args=dict(search_s=2.5, min_len_s=0.3),
         trim=dict(lead_db=-50, tail_db=-60), ext=(3, 4),
         hand=dict(release=0.12, velocity=0.5, voices=8), why=WIND_WHY.format(r='0.12')),
    dict(id='tenor-sax-vibrato', label='Tenor Sax (Vibrato)', category='Woodwinds',
         description='The same tenor saxophone with a jazz vibrato on every held note',
         tags=['saxophone', 'sax', 'tenor', 'vibrato', 'jazz', 'woodwind', 'sustained'],
         collect=lambda: recs(f'{SAX}/Vibrato', vel=1), pitch_start=-0.4, pitch_len=1.5,
         loop=True, keep_after=0.25, loop_args=dict(search_s=3.0, min_len_s=0.6),
         trim=dict(lead_db=-50, tail_db=-60), ext=(3, 4),
         hand=dict(release=0.12, velocity=0.7, voices=8), why=WIND_WHY.format(r='0.12')),
    dict(id='tenor-sax-staccato', label='Tenor Sax (Short)', category='Woodwinds',
         description='The same tenor saxophone playing short, punchy notes: for riffs and horn stabs',
         tags=['saxophone', 'sax', 'tenor', 'staccato', 'funk', 'woodwind'],
         collect=lambda: recs(f'{SAX}/Staccato'),
         trim=dict(lead_db=-40, tail_db=-60), ext=(3, 4), oneshot=True,
         hand=dict(velocity=0.5, voices=8),
         why='Set by hand: each note plays to its end, as a short note does (one-shot); two layers, and\n'
             'velocity adds half again inside each.'),
    dict(id='recorder', label='Recorder', category='Woodwinds',
         description='Baroque recorders, bass, tenor, alto and soprano, each in its own range: a pure, breathy, held tone',
         tags=['recorder', 'flute', 'baroque', 'early music', 'woodwind', 'sustained'],
         collect=recorders, select=consort,
         loop=True, keep_after=0.25, loop_args=dict(search_s=2.5, min_len_s=0.3),
         trim=dict(lead_db=-50, tail_db=-60), ext=(4, 4),
         hand=dict(release=0.1, velocity=0.6, voices=8), why=WIND_WHY.format(r='0.1')),
    dict(id='vibraphone', label='Vibraphone', category='Percussion',
         description='A vibraphone (no motor): soft mallets when played softly, hard mallets when played hard, ringing like a held pedal',
         tags=['vibraphone', 'vibes', 'mallet', 'jazz', 'bell'],
         collect=lambda: [r for r in recs(f'{ST}/Vibraphone/Soft Mallets', velfn=vibes_vel) + recs(f'{ST}/Vibraphone/Hard Mallets', velfn=vibes_vel) if r['vel']],
         trim=dict(lead_db=-30, pre_ms=4, tail_db=-56, max_s=5, max_fade_s=1.5), ext=(3, 5), harmonics=(1,), layer_db={1: 8},
         hand=dict(release=1.2, velocity=0.5, voices=32),
         why='Set by hand: the bars ring on for 1.2 s after you let go, as with the damper pedal held a\n'
             'little; soft mallets for the two soft layers, hard mallets for the loudest, and velocity\n'
             'adds half again inside each.'),
    dict(id='tubular-bells', label='Tubular Bells', category='Percussion',
         description='Orchestral tubular bells (chimes): big church-bell tones that ring for seconds, soft and loud',
         tags=['tubular bells', 'chimes', 'bells', 'orchestra', 'bell'],
         collect=lambda: recs(f'{ST}/Tubular Bells 2'),
         trim=dict(lead_db=-30, pre_ms=4, tail_db=-54, max_s=6, max_fade_s=2.0), ext=(2, 3), pitch_tol=30, harmonics=(1,),
         hand=dict(release=2.5, velocity=0.5, voices=16),
         why='Set by hand: a bell rings on for 2.5 s after you let go, then the damper stops it.'),
    dict(id='marimba', label='Marimba', category='Percussion',
         description='A concert marimba: warm wooden bars over five octaves, soft, medium and loud',
         tags=['marimba', 'mallet', 'wood', 'orchestra'],
         collect=lambda: recs(f'{ST}/Marimba'), layer_db={2: 8, 4: 4},
         trim=dict(lead_db=-30, pre_ms=4, tail_db=-58, max_s=4, max_fade_s=1.0), ext=(3, 4), harmonics=(1,),
         oneshot=True, hand=dict(velocity=0.5, voices=32),
         why='Set by hand: a bar rings until it stops (one-shot); three layers, and velocity adds half again\n'
             'inside each.'),
    dict(id='xylophone', label='Xylophone', category='Percussion',
         description='A concert xylophone with medium mallets: bright, short, woody notes, soft and loud',
         tags=['xylophone', 'mallet', 'wood', 'orchestra'],
         collect=lambda: recs(f'{ST}/Xylophone/Medium Mallets', velfn=lambda st: 1 if '_pp_' in st else 2),
         trim=dict(lead_db=-30, pre_ms=4, tail_db=-58, max_s=3, max_fade_s=0.8), ext=(4, 5), harmonics=(1,),
         oneshot=True, hand=dict(velocity=0.5, voices=32),
         why='Set by hand: a bar rings until it stops (one-shot); two layers, and velocity adds half again\n'
             'inside each.'),
    dict(id='gong', label='Gong', category='Percussion', pitched=False, fixed_keys=True,
         description='An orchestral gong (tam-tam): C4 a hit, soft to very loud; D4 a second gong; E4 a scrape',
         tags=['gong', 'tam-tam', 'orchestra', 'cymbal'],
         collect=lambda: kit([(60, f'{ST}/Gong 1', r'^gong_(p|mf|f|fff)\.wav', 'Gong'),
                              (62, f'{ST}/Gong 1', r'^gong_2_', 'Gong 2'),
                              (64, f'{ST}/Gong 1', r'^gong_scrape', 'Gong scrape')]),
         trim=dict(lead_db=-36, pre_ms=4, tail_db=-56, max_s=10, max_fade_s=3.0), oneshot=True,
         hand=dict(velocity=0.4, voices=6), tail_beats=22,
         why='Set by hand: a gong rings to its end (one-shot); four layers on C4, and velocity adds 40% again.'),
    dict(id='triangle', label='Triangle', category='Percussion', pitched=False, fixed_keys=True,
         description='An orchestral triangle: C4 open hit, D4 muted hit, E4 a hit muted by a finger, F4 a roll',
         tags=['triangle', 'orchestra', 'metal'],
         collect=lambda: kit([(60, f'{ST}/Triangles', r'^Triangle6_Hit_', 'Triangle'),
                              (62, f'{ST}/Triangles', r'^Triangle6_HitM_', 'Triangle muted'),
                              (64, f'{ST}/Triangles', r'^Triangle6_HitFM_', 'Triangle finger-muted'),
                              (65, f'{ST}/Triangles', r'^Triangle6_Roll_', 'Triangle roll')]),
         trim=dict(lead_db=-36, pre_ms=3, tail_db=-56, max_s=5, max_fade_s=1.5), oneshot=True,
         hand=dict(velocity=0.5, voices=8), tail_beats=12,
         why='Set by hand: each hit rings to its end (one-shot); two layers, and velocity adds half again.'),
    dict(id='suspended-cymbal', label='Suspended Cymbal', category='Percussion', pitched=False, fixed_keys=True,
         description='An orchestral suspended cymbal: C4 a mallet hit, D4 a stick hit, E4 the bell, F4 a roll, G4 and A4 a swell of 2 and 4 s, B4 bowed, C5 a scrape',
         tags=['cymbal', 'suspended cymbal', 'orchestra', 'swell', 'metal'],
         collect=lambda: kit([(60, f'{ST}/Suspended Cymbal 1', r'^susCymb1_hit_(pp|mp|f|fff)1', 'Cymbal'),
                              (62, f'{ST}/Suspended Cymbal 1', r'^susCymb1_hit_stick_', 'Cymbal stick'),
                              (64, f'{ST}/Suspended Cymbal 1', r'^susCymb1_hit_bell_', 'Cymbal bell'),
                              (65, f'{ST}/Suspended Cymbal 1', r'^susCymb1_roll_.*_nloop', 'Cymbal roll'),
                              (67, f'{ST}/Suspended Cymbal 1', r'^susCymb1_cresc_2s', 'Cymbal swell 2 s'),
                              (69, f'{ST}/Suspended Cymbal 1', r'^susCymb1_cresc_4s', 'Cymbal swell 4 s'),
                              (71, f'{ST}/Suspended Cymbal 1', r'^susCymb1_bow_13', 'Cymbal bowed'),
                              (72, f'{ST}/Suspended Cymbal 1', r'^susCymb1_scrape', 'Cymbal scrape')]),
         trim=dict(lead_db=-40, pre_ms=4, tail_db=-56, max_s=7, max_fade_s=2.0), oneshot=True,
         hand=dict(velocity=0.4, voices=8), tail_beats=16,
         why='Set by hand: each sound plays to its end (one-shot); hits have three or four layers, and\n'
             'velocity adds 40% again.'),
]

for _sp in INSTRUMENTS:
    _sp.setdefault('pack', PACK)
    _sp.setdefault('source', 'VCSL')

META = dict(
    title='Orchestral Extras',
    description='Tenor sax, recorders, vibraphone, tubular bells, marimba, xylophone, gong, triangle and suspended cymbal, recorded (VCSL, CC0)',
    tags=['woodwind', 'perc', 'bells', 'orchestral', 'jazz', 'classical'],
    authors=['Versilian Studios (recordings)', 'music2'],
    in_short='the instruments an orchestra or a jazz band adds, from the Versilian Community Sample Library (CC0): a '
             'tenor sax, recorders, vibraphone, tubular bells, marimba, xylophone, gong, triangle and a suspended '
             'cymbal. They complete @m2/strings, @m2/brass, @m2/woodwinds and @m2/orchestral-percussion.',
    body='''## The unpitched instruments' keys

Gong, triangle and suspended cymbal play a different sound on each key, as their descriptions say: start at
C4 (middle C).

## Choices

- **Tenor sax:** three instruments, one way of playing each (a Sampler has no key switches): straight, vibrato and
  short. Held notes loop in their steady part (crossfaded, no click).
- **Recorder:** one instrument from four recorders, each playing the notes below the next one's lowest: bass,
  tenor, alto, soprano.
- **Vibraphone:** soft mallets for its two soft layers, hard mallets for the loudest, so playing harder sounds
  brighter, as on the real instrument.
- **Xylophone:** recorded about 15 cents sharp (an orchestra's A 444); every bar tuned to A 440.
- Every recording was measured and tuned to within 5 cents of its note; silence before each trimmed; tails cut where
  they fall 54-58 dB under their peak (bells at 6 s, gong at 10 s, faded); 16-bit.''',
    credits='Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, '
            'CC0 1.0 (github.com/sgossner/VCSL). Cut, tuned, looped and mapped for music2 with `m2 pack import-sfz`.',
    left_out=["Saxello; the recorders' short and vibrato notes.", 'Vibraphone bowed; xylophone soft and hard mallets (medium kept).', 'Tubular Bells 1 (9 notes, its layers named unevenly) for Tubular Bells 2 (11 notes, two even layers).', "Gong 2: MP3 only, which music2 doesn't read.", 'Triangles 1 and 3 (one triangle kept), suspended cymbal 2 (one kept), its other bowed notes and its 1.5 s and 7.5 s swells.', "Glockenspiel and tubular glockenspiel: @m2/orchestral-percussion has VSCO 2's glockenspiel."],
)
