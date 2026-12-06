"""What goes in each pack: every instrument, where its recordings are, how it plays.

kind:   sustain  held notes: a loop found in the held part, gate mode, the instrument's release
        short    short notes (staccato, spiccato, pizzicato): played whole, oneshot
        ring     struck or plucked notes that ring (harp, mallets, timpani): played whole, oneshot
        roll     a roll held as long as the key (timpani roll): looped like sustain
pitch:  harmonic (strings, winds, brass, harp), peak (bars), timpani, bell (tubular bells), none (kit)
sources: (folder under VSCO, a regex the file name must match, a layer override or None)
"""

V = "Strings"
STR_TAGS = ["orchestra", "strings"]


def section(pid, name, plural, folder, sus, short, pizz, trem, tag, xf=0.2):
    return [
        dict(pack="strings", id=f"{pid}-sustain", label=f"{plural} (sustain)", kind="sustain", pitch="harmonic",
             sources=[(f"{V}/{folder}/{sus}", r"\.wav$", None)], release=0.4, xfade=xf,
             desc=f"A {name} section holding notes, bowed with vibrato.", tags=STR_TAGS + [tag, "sustain", "pad"]),
        dict(pack="strings", id=f"{pid}-short", label=f"{plural} (short)", kind="short", pitch="harmonic",
             sources=[(f"{V}/{folder}/{short}", r"\.wav$", None)], release=0.3,
             desc=f"A {name} section playing short, bounced notes (spiccato).", tags=STR_TAGS + [tag, "short", "spiccato", "staccato"]),
        dict(pack="strings", id=f"{pid}-pizzicato", label=f"{plural} (pizzicato)", kind="short", pitch="harmonic",
             sources=[(f"{V}/{folder}/{pizz}", r"\.wav$", None)], release=0.3, takes=1,
             desc=f"A {name} section plucking the strings (pizzicato).", tags=STR_TAGS + [tag, "pizzicato", "plucked"]),
        dict(pack="strings", id=f"{pid}-tremolo", label=f"{plural} (tremolo)", kind="sustain", pitch="harmonic",
             sources=[(f"{V}/{folder}/{trem}", r"\.wav$", None)], release=0.4, xfade=xf, loop_min=1.8,
             left_out="the fourth articulation a section plays, after sustain, short and pizzicato",
             desc=f"A {name} section moving the bow fast on one note (tremolo): tension, suspense.",
             tags=STR_TAGS + [tag, "tremolo", "sustain"]),
    ]


INSTRUMENTS = (
    section("violins", "violin", "Violins", "Violin Section", "susVib", "Spic", "Pizz", "Trem", "violin")
    + section("violas", "viola", "Violas", "Viola Section", "susvib", "spic", "pizz", "trem", "viola")
    + section("cellos", "cello", "Cellos", "Cello Section", "susvib", "spic", "pizzT", "trem", "cello")
    + [
        dict(pack="strings", id="solo-violin-sustain", label="Solo Violin (sustain)", kind="sustain", pitch="harmonic",
             sources=[(f"{V}/Solo Violin/Arco Vib", r"\.wav$", None)], release=0.3, xfade=0.12,
             desc="One violin holding notes, with vibrato.", tags=STR_TAGS + ["violin", "solo", "sustain"]),
        dict(pack="strings", id="solo-violin-short", left_out="a solo violin's spiccato is rare", label="Solo Violin (short)", kind="short", pitch="harmonic",
             sources=[(f"{V}/Solo Violin/spic", r"\.wav$", None)], release=0.3,
             desc="One violin playing short, bounced notes (spiccato).", tags=STR_TAGS + ["violin", "solo", "short", "spiccato"]),
        dict(pack="strings", id="solo-violin-pizzicato", left_out="a solo violin's pizzicato is rare", label="Solo Violin (pizzicato)", kind="short", pitch="harmonic",
             sources=[(f"{V}/Solo Violin/Pizz", r"\.wav$", None)], release=0.3,
             desc="One violin plucked (pizzicato).", tags=STR_TAGS + ["violin", "solo", "pizzicato", "plucked"]),
        dict(pack="strings", id="double-bass-sustain", label="Double Bass (sustain)", kind="sustain", pitch="harmonic",
             sources=[(f"{V}/Solo Contrabass/SusNV", r"\.wav$", None)], release=0.5, xfade=0.15,
             desc="A double bass holding notes, bowed without vibrato: the floor under the strings.",
             tags=STR_TAGS + ["bass", "double bass", "contrabass", "sustain"]),
        dict(pack="strings", id="double-bass-short", left_out="memory; Cellos (short) reach down to A#1, most of its range", label="Double Bass (short)", kind="short", pitch="harmonic",
             sources=[(f"{V}/Solo Contrabass/Spic", r"\.wav$", None)], release=0.3,
             desc="A double bass playing short, bounced notes (spiccato).", tags=STR_TAGS + ["bass", "double bass", "short", "spiccato"]),
        dict(pack="strings", id="double-bass-pizzicato", label="Double Bass (pizzicato)", kind="short", pitch="harmonic",
             sources=[(f"{V}/Solo Contrabass/Pizz", r"\.wav$", None)], release=0.3, takes=1,
             desc="A double bass plucked (pizzicato): the walking bass of the orchestra.",
             tags=STR_TAGS + ["bass", "double bass", "pizzicato", "plucked"]),
        dict(pack="strings", id="harp", label="Harp", kind="ring", pitch="harmonic",
             sources=[(f"{V}/Harp", r"\.wav$", "one")], release=1.0, voices=64, cap=5.0,
             desc="A concert harp, plucked and left to ring.", tags=STR_TAGS + ["harp", "plucked", "glissando", "arpeggio"]),
    ]
)

B = "Brass"
BR = ["orchestra", "brass"]
INSTRUMENTS += [
    dict(pack="brass", id="trumpet-sustain", label="Trumpet (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{B}/Trumpet/sus", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="A trumpet holding notes, straight tone.", tags=BR + ["trumpet", "sustain"]),
    dict(pack="brass", id="trumpet-short", label="Trumpet (short)", kind="short", pitch="harmonic",
         sources=[(f"{B}/Trumpet/stac", r"\.wav$", None)], release=0.2,
         desc="A trumpet playing short notes (staccato): fanfares, stabs.", tags=BR + ["trumpet", "short", "staccato"]),
    dict(pack="brass", id="trumpet-muted", label="Trumpet (muted)", kind="sustain", pitch="harmonic",
         sources=[(f"{B}/Trumpet/straightM-sus", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="A trumpet with a straight mute: thin, distant, buzzy.", tags=BR + ["trumpet", "mute", "muted", "sustain"]),
    dict(pack="brass", id="french-horn-sustain", label="French Horn (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{B}/F Horn/sus", r"\.wav$", None)], release=0.25, xfade=0.12,
         desc="A French horn holding notes: warm and round, the heroic film sound.", tags=BR + ["horn", "french horn", "sustain"]),
    dict(pack="brass", id="french-horn-short", label="French Horn (short)", kind="short", pitch="harmonic",
         sources=[(f"{B}/F Horn/stac", r"\.wav$", None)], release=0.2,
         desc="A French horn playing short notes (staccato).", tags=BR + ["horn", "french horn", "short", "staccato"]),
    dict(pack="brass", id="trombone-sustain", label="Trombone (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{B}/Tenor Trombone/sus", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="A tenor trombone holding notes.", tags=BR + ["trombone", "sustain"]),
    dict(pack="brass", id="trombone-short", label="Trombone (short)", kind="short", pitch="harmonic",
         sources=[(f"{B}/Tenor Trombone/stac", r"\.wav$", None)], release=0.2,
         desc="A tenor trombone playing short notes (staccato).", tags=BR + ["trombone", "short", "staccato"]),
    dict(pack="brass", id="tuba-sustain", label="Tuba (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{B}/Tuba/sus", r"\.wav$", None)], release=0.25, xfade=0.15,
         desc="A tuba holding notes: the bass of the brass.", tags=BR + ["tuba", "bass", "sustain"]),
    dict(pack="brass", id="tuba-short", label="Tuba (short)", kind="short", pitch="harmonic",
         sources=[(f"{B}/Tuba/stac", r"\.wav$", None)], release=0.2,
         desc="A tuba playing short notes (staccato).", tags=BR + ["tuba", "bass", "short", "staccato"]),
]

W = "Woodwinds"
WW = ["orchestra", "woodwinds"]
INSTRUMENTS += [
    dict(pack="woodwinds", id="flute-sustain", label="Flute (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{W}/Flute/susNV", r"_v1_", 1), (f"{W}/Flute/susvib", r"\.wav$", 2)], release=0.2, xfade=0.12,
         desc="A flute holding notes: soft notes straight and pure, louder ones with vibrato.",
         tags=WW + ["flute", "sustain"]),
    dict(pack="woodwinds", id="flute-short", label="Flute (short)", kind="short", pitch="harmonic",
         sources=[(f"{W}/Flute/stac", r"\.wav$", None)], release=0.2,
         desc="A flute playing short notes (staccato).", tags=WW + ["flute", "short", "staccato"]),
    dict(pack="woodwinds", id="piccolo-sustain", label="Piccolo (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{W}/Piccolo/Sus", r"\.wav$", "one")], release=0.2, xfade=0.1,
         desc="A piccolo holding notes: the highest, brightest woodwind.", tags=WW + ["piccolo", "flute", "sustain"]),
    dict(pack="woodwinds", id="piccolo-short", label="Piccolo (short)", kind="short", pitch="harmonic",
         sources=[(f"{W}/Piccolo/Stac", r"\.wav$", "one")], release=0.2,
         desc="A piccolo playing short notes (staccato).", tags=WW + ["piccolo", "flute", "short", "staccato"]),
    dict(pack="woodwinds", id="oboe-sustain", label="Oboe (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{W}/Oboe/Vib", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="An oboe holding notes, with vibrato: reedy and singing.", tags=WW + ["oboe", "reed", "sustain"]),
    dict(pack="woodwinds", id="oboe-short", label="Oboe (short)", kind="short", pitch="harmonic",
         sources=[(f"{W}/Oboe/Stacc", r"\.wav$", None)], release=0.2,
         desc="An oboe playing short notes (staccato).", tags=WW + ["oboe", "reed", "short", "staccato"]),
    dict(pack="woodwinds", id="clarinet-sustain", label="Clarinet (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{W}/Clarinet/susLong", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="A clarinet holding notes: dark and smooth low, clear high.", tags=WW + ["clarinet", "reed", "sustain"]),
    dict(pack="woodwinds", id="clarinet-short", label="Clarinet (short)", kind="short", pitch="harmonic",
         sources=[(f"{W}/Clarinet/stac", r"\.wav$", None)], release=0.2,
         desc="A clarinet playing short notes (staccato).", tags=WW + ["clarinet", "reed", "short", "staccato"]),
    dict(pack="woodwinds", id="bassoon-sustain", label="Bassoon (sustain)", kind="sustain", pitch="harmonic",
         sources=[(f"{W}/Bassoon/sus", r"\.wav$", None)], release=0.2, xfade=0.12,
         desc="A bassoon holding notes: the bass of the woodwinds.", tags=WW + ["bassoon", "reed", "bass", "sustain"]),
    dict(pack="woodwinds", id="bassoon-short", label="Bassoon (short)", kind="short", pitch="harmonic",
         sources=[(f"{W}/Bassoon/stac", r"\.wav$", None)], release=0.2,
         desc="A bassoon playing short notes (staccato): bouncy, comic.", tags=WW + ["bassoon", "reed", "bass", "short", "staccato"]),
]

P = "Percussion"
# The five drums' pitch (MIDI note, with cents): each drum's principal mode, (1,1), the one with overtones near 1.5
# and 1.95 times it, read from the spectra of its hits (summed, and one by one) and checked by hand; a soft hit's
# principal hides under other modes, so one number a drum. The rolls are the same drums.
TIMPANI = {1: 41.46, 2: 46.80, 3: 49.49, 4: 52.44, 5: 54.59}
PC = ["orchestra", "percussion"]
INSTRUMENTS += [
    dict(pack="orchestral-percussion", id="timpani", label="Timpani", kind="ring", pitch="timpani",
         sources=[(f"{P}/Timpani", r"_Hit_", None)], release=1.0, range=(36, 58), voices=32,
         desc="Orchestral timpani: five kettle drums, each tuned across the notes near its own.",
         tags=PC + ["timpani", "kettle drum", "drum", "epic"]),
    dict(pack="orchestral-percussion", id="timpani-roll", label="Timpani (roll)", kind="roll", pitch="timpani",
         sources=[(f"{P}/Timpani/Rolls", r"_Roll_", None)], release=0.8, xfade=0.2, range=(36, 58),
         desc="A timpani roll held as long as the key: rumbles and swells.", tags=PC + ["timpani", "roll", "drum", "epic"]),
    dict(pack="orchestral-percussion", id="glockenspiel", label="Glockenspiel", kind="ring", pitch="peak",
         sources=[(f"{P}/Glock", r"\.wav$", "one")], release=1.0, voices=64,
         desc="A glockenspiel: small steel bars, bright as bells. It plays where it sounds, high up (G5 to C8).",
         tags=PC + ["glockenspiel", "bells", "mallets", "christmas"]),
    dict(pack="orchestral-percussion", id="xylophone", label="Xylophone", kind="ring", pitch="peak",
         sources=[(f"{P}/Xylo", r"\.wav$", "one")], release=0.5, voices=64,
         desc="A xylophone: hard wooden bars, short and bright. It plays where it sounds (G4 to C8).",
         tags=PC + ["xylophone", "mallets", "wood"]),
    dict(pack="orchestral-percussion", id="marimba", label="Marimba", kind="ring", pitch="peak",
         sources=[(f"{P}/Marimba", r"\.wav$", "one")], release=0.5, voices=64,
         desc="A marimba: wooden bars over tubes, warm and round.", tags=PC + ["marimba", "mallets", "wood"]),
    dict(pack="orchestral-percussion", id="tubular-bells", label="Tubular Bells", kind="ring", pitch="bell",
         sources=[(P, r"^TB_hit_", "one")], release=2.0, voices=32,
         desc="Tubular bells (chimes): church bells in the orchestra.", tags=PC + ["tubular bells", "chimes", "bells"]),
]

# The kit: one recording set on each key, General MIDI's places where there is one.
KIT = [
    # key, name, file regex (in Percussion/), layer token regex (group 1 orders the layers), choke group, off_by
    (36, "Bass drum", r"^BDrumNewhit_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (37, "Snare drum, taps", r"^Snare2-taps_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (38, "Snare drum", r"^Snare2-HitSN_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (39, "Snare drum roll", r"^Snare2-rollSN_v\d_rr1_Sum\.wav$", r"_v(\d)_", None, None),
    (40, "Snare drum, snares off", r"^Snare2-HitNS_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (46, "Gong (tam-tam)", r"^gongHit_(p|mf|f|fff)\.wav$", r"_(p|mf|f|fff)\.", None, None),
    (47, "Suspended cymbal swell, short", r"^susCymb1-cresc-Short_v1\.wav$", None, None, None),
    (48, "Suspended cymbal swell, long", r"^susCymb1-cresc-Long_v1\.wav$", None, None, None),
    (49, "Crash cymbals (pair)", r"^cymbal-crash1_(pp|mp|mf|ff)_rr\d\.wav$", r"_(pp|mp|mf|ff)_", None, None),
    (51, "Suspended cymbal, soft mallet", r"^susCymb1-hit_(pp|mp|f|fff)_rr\d\.wav$", r"_(pp|mp|f|fff)_", None, None),
    (53, "Tambourine, shake", r"^Tamb1-Shake_v1_rr\d_Sum\.wav$", None, None, None),
    (54, "Tambourine", r"^Tamb1-Hit_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (55, "Tambourine roll", r"^Tamb1-Roll_v\d_rr1_Sum\.wav$", r"_v(\d)_", None, None),
    (56, "Cowbell", r"^Cowbell1_Hit_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (59, "Suspended cymbal, stick", r"^susCymb1-hitstick_(pp|mp|f|fff)_rr\d\.wav$", r"_(pp|mp|f|fff)_", None, None),
    (67, "Anvil", r"^Anvil_Hit1_v\d_Sum\.wav$", r"_v(\d)_", None, None),
    (68, "Brake drum", r"^BrakeDrum1_Hammer_v\d_Sum\.wav$", r"_v(\d)_", None, None),
    (69, "Ratchet", r"^Ratchet1-Crank_v1_rr\d_Sum\.wav$", None, None, None),
    (75, "Claves", r"^Claves1_Hit_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (76, "Wood block, high", r"^LogDrumHi_MedM_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (77, "Wood block, low", r"^LogDrumLo_MedM_v\d_rr\d_Sum\.wav$", r"_v(\d)_", None, None),
    (80, "Triangle, muted", r"^Triangle6-HitM_v\d_rr\d_Sum\.wav$", r"_v(\d)_", 2, None),
    (81, "Triangle", r"^Triangle6-Hit_v\d_rr\d_Sum\.wav$", r"_v(\d)_", 1, 2),
    (82, "Triangle roll", r"^Triangle6-Roll_v2_rr1_Sum\.wav$", None, 1, 2),
    (83, "Sleigh bells", r"^Sleighbells_Hit_v1_rr\d_Mid\.wav$", None, None, None),
    (84, "Bell tree", r"^BellTree_Stroke[12]_v1_Sum\.wav$", None, None, None),
]

INSTRUMENTS += [
    dict(pack="orchestral-percussion", id="orchestral-kit", label="Orchestral Percussion Kit", kind="kit", pitch="none",
         sources=[(P, r"\.wav$", None)], release=1.0, voices=64,
         desc="The orchestra's drums and cymbals on one keyboard, on the General MIDI keys: concert bass drum (C1), "
              "snare (D1), crash cymbals (C#2), gong (A#1), triangle (G#4, A4) and more.",
         tags=PC + ["drums", "cymbals", "gong", "triangle", "snare", "bass drum", "kit"]),
]

PACKS = {
    "strings": dict(label="Strings", category="Strings",
                    blurb="The orchestra's strings: violin, viola and cello sections, a solo violin, a double bass and a harp."),
    "brass": dict(label="Brass", category="Brass", blurb="The orchestra's brass: trumpet, French horn, trombone and tuba."),
    "woodwinds": dict(label="Woodwinds", category="Woodwinds",
                      blurb="The orchestra's woodwinds: flute, piccolo, oboe, clarinet and bassoon."),
    "orchestral-percussion": dict(label="Orchestral Percussion", category="Percussion",
                                  blurb="The orchestra's percussion: timpani, glockenspiel, xylophone, marimba, tubular bells, and a kit of drums, cymbals, gong and triangle."),
}
