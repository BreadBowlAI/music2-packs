# Orchestral Percussion

**In short:** the orchestra's percussion: timpani (hits and rolls), a gong, a suspended cymbal, a triangle, and a kit of the orchestra's drums and cymbals on one keyboard. Recorded, from VSCO 2 Community Edition and the Versilian Community Sample Library (both CC0: free for any use). The mallets (glockenspiel, xylophone, marimba, vibraphone, tubular bells) are in `@m2/mallets`. 6 instruments, 138 MB on disk, about 276 MB in memory when every one is open.

In a song: `import { timpani } from "@m2/orchestral-percussion/instruments";` (each instrument is named by its id in camelCase). Each way of playing is its own instrument (the Sampler has no key switches).

## Instruments

| Instrument | In code | Recorded from | Plays | Keys | Velocity layers | Takes (round robin) | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Timpani | `timpani` | VSCO 2 CE | plays to its end | C2 to A#3 | 3 | 2 | 28 | 19.1 MB | 38 MB |
| Timpani (roll) | `timpaniRoll` | VSCO 2 CE | held, looped | C2 to A#3 | 2 | 1 | 9 | 5.7 MB | 11 MB |
| Orchestral Percussion Kit | `orchestralKit` | VSCO 2 CE | plays to its end | C2 to C6 | 7 | 2 | 129 | 79.4 MB | 159 MB |
| Gong | `gong` | VCSL | plays to its end | C4 to E4 | 4 | 1 | 7 | 12.1 MB | 24 MB |
| Suspended Cymbal | `suspendedCymbal` | VCSL | plays to its end | C4 to C5 | 4 | 1 | 17 | 19.4 MB | 39 MB |
| Triangle | `triangle` | VCSL | plays to its end | C4 to F4 | 2 | 2 | 13 | 2.1 MB | 4 MB |
| **All** | | | | | | | | **138 MB** | **276 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22).

## The kit's keys

Orchestral Percussion Kit puts one sound on each key, on General MIDI's drum keys where there is one (C2 is MIDI note 36; C4, middle C, is 60).

| Key | Note | Sound | Velocity layers | Takes |
|---|---|---|---|---|
| 36 | C2 | Bass drum | 7 | 2 |
| 37 | C#2 | Snare drum, taps | 4 | 2 |
| 38 | D2 | Snare drum | 5 | 2 |
| 39 | D#2 | Snare drum roll | 3 | 1 |
| 40 | E2 | Snare drum, snares off | 4 | 2 |
| 46 | A#2 | Gong (tam-tam) | 4 | 1 |
| 47 | B2 | Suspended cymbal swell, short | 1 | 1 |
| 48 | C3 | Suspended cymbal swell, long | 1 | 1 |
| 49 | C#3 | Crash cymbals (pair) | 4 | 2 |
| 51 | D#3 | Suspended cymbal, soft mallet | 4 | 2 |
| 53 | F3 | Tambourine, shake | 1 | 2 |
| 54 | F#3 | Tambourine | 2 | 2 |
| 55 | G3 | Tambourine roll | 3 | 1 |
| 56 | G#3 | Cowbell | 4 | 2 |
| 59 | B3 | Suspended cymbal, stick | 4 | 2 |
| 67 | G4 | Anvil | 3 | 1 |
| 68 | G#4 | Brake drum | 3 | 1 |
| 69 | A4 | Ratchet | 1 | 2 |
| 75 | D#5 | Claves | 3 | 2 |
| 76 | E5 | Wood block, high | 3 | 2 |
| 77 | F5 | Wood block, low | 3 | 2 |
| 80 | G#5 | Triangle, muted | 2 | 2 |
| 81 | A5 | Triangle (a muted triangle stops the open one) | 2 | 2 |
| 82 | A#5 | Triangle roll (a muted triangle stops the open one) | 1 | 1 |
| 83 | B5 | Sleigh bells | 1 | 2 |
| 84 | C6 | Bell tree | 1 | 2 |

## The gong's, cymbal's and triangle's keys

Each plays a different sound on each key, from C4 (middle C):

- **Gong:** C4 a hit, soft to very loud (4 layers); D4 a second gong; E4 a scrape.
- **Suspended Cymbal:** C4 a soft-mallet hit, D4 a stick hit, E4 the bell, F4 a roll, G4 and A4 a swell of 2 and 4 s, B4 bowed, C5 a scrape.
- **Triangle:** C4 open hit, D4 muted hit, E4 a hit muted by a finger, F4 a roll.

The kit's gong (A#2) and its suspended cymbal hits are the same recordings as the Gong's and the Suspended Cymbal's (VCSL includes VSCO 2 CE's recordings): the kit puts one of each on its General MIDI key beside the drums; the instruments play more ways of playing them.

## How it was made

- **VSCO 2 CE's instruments** (Timpani, Timpani (roll), Orchestral Percussion Kit) were made by the first round's orchestra track: a script read each file's
  name (note, velocity layer, take), measured each recording's pitch and tuned it back when more than 5 cents off,
  trimmed the silence before it and faded its end, found a loop in each held note (crossfaded, so it holds with no
  click), wrote an SFZ for each instrument, then `m2 pack import-sfz`. Their levels: a mezzo-forte note (velocity
  80) of each about -20 LUFS on its own, with a full-velocity note under -2 dBFS and a 3-note chord at velocity 0.8
  unclipped; the velocity layers 3 to 6 dB apart.
- **VCSL's instruments** (Gong, Suspended Cymbal, Triangle) were made by the first round's VCSL track the same way (pitch measured and tuned
  to within 5 cents, silence trimmed, tails cut where they fade 54 to 60 dB under their peak, loops in held notes),
  and levelled so a short phrase plays at about -22 LUFS with peaks under -3 dBFS, as the grand piano does. They
  came into this pack unchanged in their sound.
- **Files:** 16-bit WAV at 44.1 kHz (the recordings' own rate), stereo, each made as loud as 16 bits allow, its region's `volume` giving its level back.

## Credits

- **VS Chamber Orchestra: Community Edition (VSCO 2 CE)** by **Versilian Studios**: recorded by **Sam Gossner** and Simon Dalzell, sample cutting by Elan Hickler / Soundemote. <https://github.com/sgossner/VSCO-2-CE>. CC0 1.0.
- **Versilian Community Sample Library (VCSL)** by **Sam Gossner / Versilian Studios LLC**. <https://github.com/sgossner/VCSL>. CC0 1.0.

Anyone may use them for anything (`LICENSE`). Thank you, Versilian Studios. Prepared for music2 by music2's contributors; this pack is CC0 1.0 too.

## What it leaves out

- **The mallets** (glockenspiel, xylophone, marimba, tubular bells), which the first round had here: they are in `@m2/mallets`, made from VCSL's, which hold these same recordings (byte for byte) and more velocity layers. One of each instrument, in its family's pack.
- Congas, bongos and other Latin drums, the alien and zap effects, the bowed cymbal: not orchestral.
- VCSL's Gong 2 (MP3 only, which music2 doesn't read), Triangles 1 and 3 (one triangle kept), Suspended Cymbal 2 (one kept), its other bowed notes and its 1.5 s and 7.5 s swells.
- No crossfade between velocity layers (gap #22).

## What the import said

- Timpani: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Timpani (roll): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Orchestral Percussion Kit: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Gong: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (40%) follows a curve: soft notes are up to 1.2 dB louder than in SFZ
- Triangle: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Suspended Cymbal: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (40%) follows a curve: soft notes are up to 1.2 dB louder than in SFZ
