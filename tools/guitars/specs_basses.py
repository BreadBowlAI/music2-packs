"""@m2/basses: a bass guitar (a hollow-body bass) and a bright solid-body bass played with the fingers, a bass played
with a pick, and an upright (double) bass played pizzicato, recorded (Karoryfer Samples and D. Smolken, all CC0)."""
import sources2 as S

PACK = 'basses'
SRC = S.SRC
KAR = 'Karoryfer Samples'

BASS_WHY = ('Set by hand: {what};\n'
            'each note retuned to within a few cents and its level evened out across the keyboard; the layers meet with a\n'
            'small step and velocity adds the rest; the tails cut at {cap} s, faded.')

FASHION = dict(id='bright-bass', pack=PACK, label='Bright Bass', category='Bass',
               description='A solid-body electric bass played with the fingers, straight into the desk: its recordings have a weak low end and a sharp pluck, good for funk; add EQ under 110 Hz for a full sound',
               tags=['bass', 'bright', 'funk', 'clean', 'rock', 'pop'],
               collect=S.fashionbass,
               # from D1 up: its A0 and C1 were played on a slackened string, and glide down 60 to 90 cents as they ring
               select=lambda rs: [r for r in rs if r['note'] >= 26 and (r['trigger'] == 'release' or r['layer'] != 3)],
               best_takes={1: 2, 2: 2, 4: 2, 5: 2, ('release', 1): 2},
               rename=lambda r: f"bass_{r['note']}_{['', 'pp', 'p', 'mf', 'f', 'ff'][r['layer']] if r['trigger'] == 'attack' else 'release'}_{r['rr']}",
               layers={1: (1, 40), 2: (41, 70), 4: (71, 110), 5: (111, 127)}, mono=True, ext=(3, 2),
               trim=dict(pre_ms=2, tail_db=-40, max_s=3.5, fade_frac=0.25, fade_min=0.3, fade_max=0.9),
               pitch=dict(len=0.6, skip=0.15), level=dict(vt=0.6, steps=(0.5, 2.0), clip_db=12, keyboard_flat=0.5),
               release=dict(db=-12.0, trim=dict(pre_ms=1, tail_db=-50, max_s=1.0, fade_frac=0.2, fade_min=0.05, fade_max=0.2)),
               hand=dict(mode='gate', release=0.05, voices=16),
               why=BASS_WHY.format(what='16 notes recorded, D1 to A4, every third one (fifths tuning), each playing the notes beside\n'
                                   'it, D1 down to B0; 4 of its 5 layers (pp, p, f, ff) and 2 of 3 takes; the string\'s sound as you let go,\n'
                                   '12 dB down, as its SFZ has it 8 dB down and fading the longer a note is held', cap=3.5),
               source='Karoryfer Fashionbass', licence=f'{SRC}/karoryfer-fashionbass/x/Fashionbass/LICENSE',
               demo=dict(chord=[40, 47], held=33, range=(28, 60)),
               credit_short="Karoryfer Samples' Fashionbass (CC0)",
               credit='Bright bass: Karoryfer Samples, "Fashionbass", a Killer KB-Simmony bass played and mapped by D. Smolken: '
                      'https://github.com/sfzinstruments/karoryfer.fashionbass (release v1.001). CC0 1.0 (the repository\'s '
                      'LICENSE, and Karoryfer\'s free samples page: "All our free sample libraries are under a Creative Commons Zero license").')

DARKBLACK = dict(id='bass-guitar', pack=PACK, label='Bass Guitar', category='Bass',
                 description='A hollow-body electric bass (a Washburn AB-95, five strings) played with the fingers: warm and full, every note recorded, with the string\'s sound as you let go',
                 tags=['bass', 'warm', 'jazz', 'soul', 'pop'],
                 collect=lambda: S.blackandblue('darkblack') + S.blackandblue('darkblack', 'rel'),
                 select=lambda rs: [r for r in rs if r['trigger'] == 'release' or r['layer'] in (1, 3, 4)],
                 best_takes={1: 1, 3: 2, 4: 2, ('release', 1): 2},
                 rename=lambda r: f"hollow_{r['note']}_{['', 'p', 'mp', 'mf', 'f'][r['layer']] if r['trigger'] == 'attack' else 'release'}_{r['rr']}",
                 layers={1: (1, 47), 3: (48, 95), 4: (96, 127)}, mono=True, ext=(1, 3),
                 trim=dict(pre_ms=2, tail_db=-40, max_s=4.0, fade_frac=0.25, fade_min=0.3, fade_max=1.0),
                 pitch=dict(len=0.6, skip=0.15), level=dict(vt=0.6, steps=(0.5, 2.0), clip_db=12, keyboard_flat=0.5),
                 release=dict(db=-14.0, trim=dict(pre_ms=1, tail_db=-50, max_s=1.0, fade_frac=0.2, fade_min=0.05, fade_max=0.2)),
                 hand=dict(mode='gate', release=0.25, voices=16),
                 why=BASS_WHY.format(what='every note B0 to E4; 3 of its 4 layers (p, mf, f: mp sounds like p) and 2 of 4 takes (1 of\n'
                                     'the soft ones); the string\'s sound as you let go, 14 dB down (its SFZ has it off unless turned up)', cap=4),
                 source='Karoryfer Black And Blue Basses (darkblack)', licence=f'{SRC}/karoryfer-black-and-blue-basses/x/license',
                 demo=dict(chord=[40, 47], held=33, range=(28, 60)),
                 credit_short="Karoryfer Samples' Black And Blue Basses (CC0)",
                 credit='Bass guitar (a hollow-body bass) and pick bass: Karoryfer Samples, "Black And Blue Basses" (darkblack and babyblue): '
                        'https://github.com/sfzinstruments/karoryfer.black-and-blue-basses (release v1.002). CC0 1.0.')

BABYBLUE = dict(id='pick-bass', pack=PACK, label='Pick Bass', category='Bass',
                description='An electric bass (five strings, bridge pickup) played with a pick: bright and punchy, every note recorded, for rock and pop',
                tags=['bass', 'bright', 'rock', 'pop'],
                collect=lambda: S.blackandblue('babyblue'),
                best_takes=2,
                rename=lambda r: f"pick_{r['note']}_{['', 'f', 'ff'][r['layer']]}_{r['rr']}",
                layers={1: (1, 63), 2: (64, 127)}, mono=True, ext=(1, 3),
                trim=dict(pre_ms=2, tail_db=-40, max_s=4.0, fade_frac=0.25, fade_min=0.3, fade_max=1.0),
                pitch=dict(len=0.6, skip=0.15), level=dict(vt=0.6, steps=(0.5, 2.0), clip_db=12, keyboard_flat=0.5),
                hand=dict(mode='gate', release=0.25, voices=16),
                why=BASS_WHY.format(what='every note B0 to D#4; both layers (f, ff) and 2 of their 4 and 8 takes', cap=4),
                source='Karoryfer Black And Blue Basses (babyblue)', licence=f'{SRC}/karoryfer-black-and-blue-basses/x/license',
                demo=dict(chord=[40, 47], held=33, range=(28, 60)),
                credit_short="Karoryfer Samples' Black And Blue Basses (CC0)",
                credit=DARKBLACK['credit'])

MEAT = dict(id='upright-bass', pack=PACK, label='Upright Bass', category='Bass',
            description='A double bass (a 1958 Otto Rubner) plucked pizzicato: round, woody jazz and folk bass in four layers',
            tags=['bass', 'acoustic', 'jazz', 'warm', 'soul'],
            collect=S.meatbass, best_takes=2,
            rename=lambda r: f"upright_{r['note']}_v{r['layer']}_{r['rr']}",
            layers={1: (1, 32), 2: (33, 64), 3: (65, 96), 4: (97, 127)}, mono=True, ext=(2, 2),
            trim=dict(pre_ms=2, tail_db=-42, max_s=3.2, fade_frac=0.25, fade_min=0.3, fade_max=0.8),
            pitch=dict(len=0.6, skip=0.15), level=dict(vt=0.6, steps=(0.5, 2.0), clip_db=12, keyboard_flat=0.5),
            hand=dict(mode='gate', release=0.4, voices=16),
            why=BASS_WHY.format(what='14 notes recorded, every third one (fifths tuning), each playing the notes beside it; all 4\n'
                                'layers and 2 of 4 takes, the unclipped ones first; a lifted finger lets the string ring 0.4 s', cap=3.2),
            source='Karoryfer Meatbass (pizzicato)', licence=f'{SRC}/karoryfer-meatbass/x/Meatbass/LICENSE',
            demo=dict(chord=[40, 47], held=33, range=(28, 60)),
            credit_short="Karoryfer Samples' Meatbass (CC0)",
            credit='Upright bass: Karoryfer Samples, "Meatbass", a 1958 Otto Rubner double bass played and mapped by '
                   'D. Smolken (Drogomir Smolken), recorded by Ludwik Zamenhof: https://github.com/sfzinstruments/karoryfer.meatbass '
                   '(release v1.001). CC0 1.0.')

INSTRUMENTS = [DARKBLACK, FASHION, BABYBLUE, MEAT]

META = dict(
    title='Basses',
    description='Recorded basses: a solid-body and a hollow-body bass played with the fingers, a pick bass and an upright bass (CC0)',
    tags=['bass', 'warm', 'clean', 'jazz', 'rock', 'funk'],
    authors=['Karoryfer Samples (recordings)', 'D. Smolken (playing and mapping)', 'music2'],
    in_short='basses recorded note by note, so they sound like the real instruments: a bass guitar (a hollow-body bass '
             'played with the fingers, warm and full), a bright solid-body bass played with the fingers, an electric bass '
             'played with a pick, and an upright (double) bass played pizzicato, all from Karoryfer Samples (CC0).',
    licence_file=f'{SRC}/karoryfer-meatbass/x/Meatbass/LICENSE',
    body='''## How they were made

Each instrument is a generated SFZ, imported with `m2 pack import-sfz`, then set by hand. For every recording
kept: its pitch measured and its region retuned when more than 2 cents off (over the loud first half second: low
notes glide down a few cents as they ring); its start moved to its attack (the Black And Blue recordings have 10 to
25 ms of a finger or pick touching the string first, which made notes late: now under 10 ms), its first 1.5 ms faded
in, so it starts without a click; takes with a glitch in them passed over for clean ones; its tail cut at 3.2 to 4 s and the last second faded out
(the upright has fallen about 35 dB there, the bright bass about 20, the bass guitar and the pick bass (Black And
Blue), which ring longest, 15 dB: a note held longer fades away early); its level evened out across the keyboard, and each velocity layer placed so it
meets the next with a step of under 2 dB, velocity adding the rest; 16-bit, mono (they were recorded mono, or
nearly), at their own 44.1 kHz.

Velocity changes the tone as well as the level: each layer is a recording played that hard. Each note has two
takes that take turns, so a repeated note doesn't sound like a machine. The bass guitar and the bright bass play
the string's own sound as you let go of a key (a release sound), as their SFZs do.

Start with the Bass Guitar: it is full from its lowest note up. The Bright Bass's recordings have a weak low end
(each note's lowest harmonic 10 to 20 dB under the next ones) and a sharp pluck, 6 to 10 dB over the note: good for
funk, cutting through a busy mix; for a full sound, add EQ under 110 Hz (`@m2/mixing`'s eq).

The recordings are dry, straight from the bass (the upright from a microphone): add an amp or a compressor from
`@m2/effects` to taste.''',
    left_out=[
        'Slap bass: no recording with a licence that allows a pack (CC0 or CC-BY) was found.',
        "Sneakybass (the same double bass, very quiet, every note) as the upright's softest layer: it was recorded another night, with much more rumble under the note and a darker top, so it doesn't blend with Meatbass's softest layer.",
        "The bright bass's mf layer (between its p and f, and like its f), its F#0, A0 and C1 (on a slackened string: they glide down 60 to 90 cents as they ring) and 1 of 3 takes; the bass guitar's mp layer (it sounds like p), 2 of 4 takes, and its ghost, staccato and behind-the-bridge notes; the pick bass's extra low notes (fake_det, fake_ntp) and 2 of 4 (f) and 6 of 8 (ff) takes; the upright's 2 of 4 takes, its arco (bowed) notes and its percussive noises.",
        "Karoryfer's filter, vibrato, unison and swell controls: the Sampler has no filter or LFO; each needs a controller moved.",
    ],
)
