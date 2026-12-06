# World

**In short:** recorded instruments from around the world, from the Versilian Community Sample Library and the Discord SFZ GM Bank (CC0): thumb pianos, a balafon, a Vietnamese zither, a sitar, harmonicas, an ocarina, a didgeridoo, folk strings, chimes and a hand percussion kit.

In a song: `import { kalimba } from "@m2/world/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Velocity layers | Takes (round robin) | Keys | A held note | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Kalimba | `kalimba` | VCSL | 1 | 2 | F2–F7 | rings out | 27 | 9.6 MB | 19 MB |
| Mbira | `mbira` | VCSL | 1 | 2 | G2–F#6 | rings out | 24 | 9.7 MB | 19 MB |
| Balafon | `balafon` | VCSL | 3 | 1 | A3–A#6 | rings out | 18 | 2.0 MB | 4 MB |
| Dan Tranh | `dan-tranh` | VCSL | 3 | 1 | G#2–D#6 | fades | 48 | 16.1 MB | 32 MB |
| Sitar | `sitar` | Discord SFZ GM Bank | 2 (the soft one the same recordings, darker) | 1 | A#1–A5 | fades | 52 | 19.2 MB | 38 MB |
| Harmonica | `harmonica` | VCSL | 2 | 1 | G3–F7 | held (loops) | 38 | 4.2 MB | 8 MB |
| Chromatic Harmonica | `chromatic-harmonica` | VCSL | 2 | 1 | A2–F7 | held (loops) | 52 | 6.2 MB | 12 MB |
| Ocarina | `ocarina` | VCSL | 1 | 1 | E4–F#6 | held (loops) | 22 | 5.2 MB | 10 MB |
| Didgeridoo | `didgeridoo` | VCSL | 1 | 3 | G#1–F#2 | held (loops) | 3 | 2.9 MB | 6 MB |
| Strumstick | `strumstick` | VCSL | 3 | 1 | A#2–D6 | fades | 57 | 30.2 MB | 60 MB |
| Folk Harp | `folk-harp` | VCSL | 2 | 1 | A#1–C7 | fades | 58 | 31.2 MB | 62 MB |
| Hand Chimes | `hand-chimes` | VCSL | 1 | 1 | G#3–F7 | fades | 19 | 14.3 MB | 29 MB |
| Bowed Psaltery | `bowed-psaltery` | VCSL | 1 | 1 | F4–B6 | held (loops) | 11 | 4.4 MB | 9 MB |
| Hand Percussion | `hand-percussion` | VCSL | 4 | 3 | C2–D6 | rings out | 151 | 21.5 MB | 43 MB |
| **All** | | | | | | | | **177 MB** | **353 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole, as 32-bit
numbers (gaps #22).

## Tuning

The mbira, kalimba and balafon are tuned by their makers to their own scales, not to the piano's. Each recording
was measured and its region tuned to the nearest piano note, so they play in tune with everything else.

## The sitar

Recorded by Dr. Narayan Bhagawan Raikar, one note of each white key from C2 to G5; each black key plays the
note above or below it, a semitone away. It was recorded at one dynamic, so a soft note (velocity under 0.51) plays
the same recording through a gentle low-pass, as its own SFZ opened a filter with velocity; each recording was
retuned to within a few cents (they were about 10 cents sharp) and its level evened out. Its sympathetic
strings ring on 1.5 s after a key is let go.

## The hand percussion kit's keys

| Key | Piece |
|---|---|
| 36 | Cajon (bass) |
| 38 | Cajon (slap) |
| 40 | Cajon (tone) |
| 41 | Frame drum (large) |
| 43 | Frame drum (small) |
| 45 | Frame drum (large, muted) |
| 47 | Frame drum (small, muted) |
| 48 | Darbuka 1 |
| 50 | Darbuka 2 |
| 52 | Darbuka 3 |
| 53 | Darbuka 4 |
| 54 | Tambourine |
| 55 | Darbuka 5 |
| 56 | Cowbell |
| 57 | Cowbell (muted) |
| 58 | Vibraslap |
| 60 | Bongo (high) |
| 61 | Bongo (low) |
| 62 | Conga (muted) |
| 63 | Conga (open) |
| 64 | Tumba (low conga) |
| 65 | Quinto (high conga) |
| 66 | Quinto (muted) |
| 67 | Agogo (high) |
| 68 | Agogo (low) |
| 69 | Cabasa |
| 70 | Shaker (hit) |
| 71 | Bongo (high, muted) |
| 72 | Bongo (low, muted) |
| 73 | Guiro (short) |
| 74 | Guiro (long) |
| 75 | Claves |
| 76 | Woodblock |
| 77 | Slit drum (low) |
| 78 | Slit drum (high) |
| 79 | Tambourine (shake) |
| 82 | Shaker |
| 83 | Sleigh bells |
| 84 | Bell tree |
| 85 | Finger cymbals |
| 86 | Nepalese hand bell |

## Credits

Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, CC0 1.0 (github.com/sgossner/VCSL). Cut, tuned, looped and mapped for music2 with `m2 pack import-sfz`.

Sitar: recorded and contributed by Dr. Narayan Bhagawan Raikar to the Discord SFZ GM Bank (https://github.com/sfzinstruments/Discord-SFZ-GM-Bank, commit 7a9c478, `Discord GM/Melodic/105-Sitar`): "// License: CC0, Dr. Narayan Bhagawan Raikar" (its Sitar.sfz). CC0 1.0. Cut, tuned and mapped for music2 with `m2 pack import-sfz`.

Licence: CC0-1.0 (public domain), in `LICENSE`: every recording here is CC0.

## What was left out, and why

- Kalimba from Kenya (15 tines; the Tanzanian one has 27), the Mavembe and Nyunga Nyunga mbiras (one mbira kept).
- Harmonica in F and both harmonicas' vibrato playing; the small ocarina, and the ocarina's vibrato.
- Dan tranh vibrato, tremolo, glides and effects; the psaltery plucked and spiccato; the balafon's soft and hard mallets (traditional kept).
- Didgeridoo phrases, barks and taps: they play to their end, the drones only while held, and a Sampler has one mode for all its sounds.
- Wine glasses (4 notes), ocean drum, flexatone, ratchet, mark trees, single bell-tree notes, rolls and the older ("Legacy") percussion recordings.
- The sitar's slides (`Ssld`, played legato from one note into the next): a Sampler plays each note on its own.

## What the import and the Sampler couldn't keep

- Kalimba: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
- Mbira: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
- Balafon: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Dan Tranh: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Harmonica: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (40%) follows a curve: soft notes are up to 1.2 dB louder than in SFZ
- Chromatic Harmonica: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (40%) follows a curve: soft notes are up to 1.2 dB louder than in SFZ
- Ocarina: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Didgeridoo: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Strumstick: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Folk Harp: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Hand Chimes: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
- Bowed Psaltery: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Hand Percussion: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Sitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
