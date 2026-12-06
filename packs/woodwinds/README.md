# Woodwinds

**In short:** the woodwinds: the orchestra's flute, piccolo, oboe, clarinet and bassoon, each held (sustain) and short, and a tenor sax (held, with vibrato, short) and baroque recorders. Recorded, from VSCO 2 Community Edition and the Versilian Community Sample Library (both CC0: free for any use). 14 instruments, 121 MB on disk, about 242 MB in memory when every one is open.

In a song: `import { fluteSustain } from "@m2/woodwinds/instruments";` (each instrument is named by its id in camelCase). Each way of playing is its own instrument (the Sampler has no key switches).

## Instruments

| Instrument | In code | Recorded from | Plays | Keys | Velocity layers | Takes (round robin) | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Flute (sustain) | `fluteSustain` | VSCO 2 CE | held, looped | A#3 to D7 | 2 | 2 | 23 | 11.9 MB | 24 MB |
| Flute (short) | `fluteShort` | VSCO 2 CE | plays to its end | G4 to D7 | 3 | 2 | 46 | 3.8 MB | 8 MB |
| Piccolo (sustain) | `piccoloSustain` | VSCO 2 CE | held, looped | F5 to A7 | 1 | 1 | 5 | 2.4 MB | 5 MB |
| Piccolo (short) | `piccoloShort` | VSCO 2 CE | plays to its end | G#5 to C8 | 1 | 1 | 5 | 0.3 MB | 1 MB |
| Oboe (sustain) | `oboeSustain` | VSCO 2 CE | held, looped | G#3 to G6 | 2 | 1 | 18 | 10.0 MB | 20 MB |
| Oboe (short) | `oboeShort` | VSCO 2 CE | plays to its end | G#3 to G6 | 3 | 2 | 51 | 6.4 MB | 13 MB |
| Clarinet (sustain) | `clarinetSustain` | VSCO 2 CE | held, looped | C3 to G6 | 3 | 1 | 33 | 16.7 MB | 33 MB |
| Clarinet (short) | `clarinetShort` | VSCO 2 CE | plays to its end | C3 to G6 | 3 | 2 | 64 | 4.7 MB | 9 MB |
| Bassoon (sustain) | `bassoonSustain` | VSCO 2 CE | held, looped | G#1 to F5 | 2 | 1 | 25 | 13.1 MB | 26 MB |
| Bassoon (short) | `bassoonShort` | VSCO 2 CE | plays to its end | G#1 to D5 | 2 | 2 | 46 | 4.8 MB | 10 MB |
| Tenor Sax (sustain) | `tenorSaxSustain` | VCSL | held, looped | F2 to G#6 | 2 | 1 | 46 | 22.0 MB | 44 MB |
| Tenor Sax (vibrato) | `tenorSaxVibrato` | VCSL | held, looped | G2 to F#6 | 1 | 1 | 19 | 9.9 MB | 20 MB |
| Tenor Sax (short) | `tenorSaxShort` | VCSL | plays to its end | F2 to G#6 | 2 | 1 | 40 | 4.1 MB | 8 MB |
| Recorder | `recorder` | VCSL | held, looped | D3 to E7 | 1 | 1 | 22 | 11.3 MB | 22 MB |
| **All** | | | | | | | | **121 MB** | **242 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22).

## How it was made

- **VSCO 2 CE's instruments** (Flute (sustain), Flute (short), Piccolo (sustain), Piccolo (short), Oboe (sustain), Oboe (short), Clarinet (sustain), Clarinet (short), Bassoon (sustain), Bassoon (short)) were made by the first round's orchestra track: a script read each file's
  name (note, velocity layer, take), measured each recording's pitch and tuned it back when more than 5 cents off,
  trimmed the silence before it and faded its end, found a loop in each held note (crossfaded, so it holds with no
  click), wrote an SFZ for each instrument, then `m2 pack import-sfz`. Their levels: a mezzo-forte note (velocity
  80) of each about -20 LUFS on its own, with a full-velocity note under -2 dBFS and a 3-note chord at velocity 0.8
  unclipped; the velocity layers 3 to 6 dB apart.
- **VCSL's instruments** (Tenor Sax (sustain), Tenor Sax (vibrato), Tenor Sax (short), Recorder) were made by the first round's VCSL track the same way (pitch measured and tuned
  to within 5 cents, silence trimmed, tails cut where they fade 54 to 60 dB under their peak, loops in held notes),
  and levelled so a short phrase plays at about -22 LUFS with peaks under -3 dBFS, as the grand piano does. They
  came into this pack unchanged in their sound; the saxes were renamed as this pack names its instruments (`tenorSax` is `tenorSaxSustain`, `tenorSaxStaccato` is `tenorSaxShort`).
- **Silent notes filled:** the first round's Tenor Sax (short) played nothing below velocity 64 on F2 to A#2 and
  F6 to G#6 (its soft layer has fewer notes); those keys now play its loud recording there, 5 dB softer.
- **Tuning checked again** when they moved here: each recording's pitch was measured three ways (the spectrum's peak,
  a pitch track, and the fundamental's frequency moment by moment, which a vibrato doesn't fool), its `tune`
  applied. Where all three agree it was more than 3 cents off, its `tune` is set right: 20 recordings (8 of the
  recorder's, 4 of the vibrato sax's, 8 of the short sax's; the first round had turned two vibrato notes the wrong
  way, 12 and 16 cents sharp). Where they disagree (the short sax's 0.2 s notes, which scoop up into their pitch,
  and some vibrato notes) the first round's tuning is kept.
- **Files:** 16-bit WAV at 44.1 kHz (the recordings' own rate), stereo, each made as loud as 16 bits allow, its region's `volume` giving its level back.

## The saxes and recorders

- **Tenor sax:** three instruments, one way of playing each: held (straight tone, two layers), held with a jazz vibrato, and short notes for riffs and stabs (two layers). Held notes loop in their steady part and stop over 0.12 s when let go, as the player stops the breath.
- **Recorder:** one instrument from four baroque recorders, each playing the notes below the next one's lowest: bass, tenor, alto, then soprano (D3 to E7). Let go over 0.1 s.

## Credits

- **VS Chamber Orchestra: Community Edition (VSCO 2 CE)** by **Versilian Studios**: recorded by **Sam Gossner** and Simon Dalzell, sample cutting by Elan Hickler / Soundemote. <https://github.com/sgossner/VSCO-2-CE>. CC0 1.0.
- **Versilian Community Sample Library (VCSL)** by **Sam Gossner / Versilian Studios LLC**. <https://github.com/sgossner/VCSL>. CC0 1.0.

Anyone may use them for anything (`LICENSE`). Thank you, Versilian Studios. Prepared for music2 by music2's contributors; this pack is CC0 1.0 too.

## What it leaves out

- Flute (sustain): its soft layer is the straight (no vibrato) recording and its loud layer the vibrato one: VSCO 2 CE has one vibrato layer.
- Piccolo: VSCO 2 CE has 5 notes of it, so each recording plays up to 4 notes away.
- Flute (short): VSCO 2 CE's staccato flute starts at A4, so it plays from G4 (the sustained flute from A#3).
- Clarinet: VSCO 2 CE's recordings named F#5 sound F (measured), so they play as F; F# is the F or G next to it.
- Oboe straight (no vibrato), bassoon with vibrato and the flute's expressive vibrato: left out, the ones kept are the usual sound.
- VCSL's saxello, and the recorders' short and vibrato notes.
- Other saxophones (alto, soprano, baritone): no free recording was found with a licence that allows a pack.
- No legato, no crossfade between velocity layers, no key switches (gap #22).

## What the import said

- Flute (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Flute (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Piccolo (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
- Piccolo (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
- Oboe (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Oboe (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Clarinet (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Clarinet (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Bassoon (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Bassoon (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Tenor Sax (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Tenor Sax (vibrato): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Tenor Sax (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Recorder: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
