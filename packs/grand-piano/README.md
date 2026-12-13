# Grand Piano

**In short:** a recorded concert-style grand piano for music2: Alexander Holm's Salamander Grand Piano V3 (a Yamaha C5), 8 of its 16 loudness layers, every key from A0 to C8, tuned to equal temperament and evened in level. It plays soft and round at low velocity and bright and ringing at high velocity. CC BY 3.0: keep the credit below.

In a song: `import { grandPiano } from "@m2/grand-piano/instruments";`, with `"@m2/grand-piano" = "0.2"` under `[dependencies]` in `music2.toml` (`m2 pack get @m2/grand-piano` gets it).

**New in 0.2.0.** 0.1.0 played the lite SFZ edition of Salamander: 4 loudness layers, with the piano's own concert tuning. 0.2.0 is made again from Salamander's full 48 kHz recordings: 8 layers, tuned to equal temperament, evened in level, cleaned, and kept as FLAC. It sounds different, so a song that asks for `"0.1"` keeps 0.1.0 until you change it to `"0.2"`.

## The instrument

| Instrument | Id | Recorded from | Velocity layers | Takes | Keys | A held note | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Grand Piano | `grand-piano` | Salamander Grand Piano V3 | 8 | 1 | A0–C8 | fades (up to 10 s in the bass, 5 s at the top) | 328 | 53 MB | 606 MB |

"In memory" is what music2 holds while a song plays it: every recording decoded whole, as 32-bit numbers (gaps #22).

**How hard to play.** Each layer is a recording of the key struck that hard, so velocity changes the tone, not only the level:

| `velocity` in a song | MIDI velocity | Layer (of Salamander's 16) |
|---|---|---|
| 0.00–0.22 | 1–28 | 1 |
| 0.23–0.31 | 29–40 | 2 |
| 0.32–0.41 | 41–52 | 4 |
| 0.42–0.51 | 53–65 | 6 |
| 0.52–0.62 | 66–79 | 9 |
| 0.63–0.74 | 80–94 | 12 |
| 0.75–0.87 | 95–110 | 14 |
| 0.88–1.00 | 111–127 | 16 |

Velocity 0.3–0.5 is a soft ballad touch (darker, rounder); 0.75–0.9 is a bright pop chord; 1.0 is the hardest. The level follows about 32 × log10(velocity) dB: 0.5 is about 10 dB under 1.0, 0.25 about 19 dB under. Middle C's brightness (spectral centroid of its first 0.3 s) goes from 548 Hz at 0.3 to 998 Hz at 0.85.

**The sustain pedal.** A song can't press the pedal: in music2 it works only live, from a MIDI keyboard (gaps #24). Write a pedalled note as a long note: hold it until the pedal would come up (just after the next chord's bass note), and end it where the same key is struck again.

## Choices

- **Source:** Salamander Grand Piano V3 at 48 kHz, 24-bit (archive.org), the best-sampled grand under an open licence: 16 loudness layers, every minor third, stereo (two AKG C414s, AB, about 12 cm over the strings), with a key-up sound for every key.
- **8 layers of 16:** layers 1, 2, 4, 6, 9, 12, 14, 16, picked so each step up is about as large in loudness and in brightness as the next (2.4–4.3 dB, 120–230 cents of brightness). All 16 would take about twice the memory (1.2 GB) for steps too small to hear in a mix.
- **Tuning:** each recording's pitch was measured by fitting its overtones (a piano string's overtones run a little sharp; the fit allows for it) and tuned to equal temperament: every key at three velocities measures within 5 cents of its note (median 0.0, worst 4.6). Salamander was recorded with a concert stretch (A0 25 cents flat, A7 38 sharp) and its top C a semitone sharp; here it sits with synths, basses and guitars tuned to A = 440 Hz.
- **Level:** every recording evened to the same loudness over its first 0.4 s (K-weighted, as LUFS measures), so no key or layer sticks out (neighbouring keys within 0.4 dB); from C6 up it falls gently, 2 dB by C8, as a real piano thins out. As loud as `@m2/classic-keys`' upright: a single note at velocity 0.85 peaks at −12.5 dBFS (median of all 88 keys; the top keys up to −8); a 7-note chord at 0.8 near −4.5 dBFS, a two-handed 10-note one near −2.
- **Cleaned:** Salamander was exported with no low cut and carries room rumble (in some soft recordings more than the note), steps and knocks: a low cut under each note (half its fundamental, 20–100 Hz), and after the strike a steeper one under 0.7 × the fundamental (the strike keeps its knock). Four recordings had a noise late in their ring and end just before it; F#3's hardest layer has a thump 3 s in, so it plays the 15th layer's F#3. Three notes miss an overtone in every layer, which their neighbours have (a dead spot of the string or the microphones): A1's fundamental, C3's 4th overtone and F#3's fundamental get it back with a narrow boost (5–12 dB). Silence before the hammer trimmed (2 ms kept, faded in), so every note starts on time.
- **Length:** each recording ends where it has died away (60 dB under its peak, or near its noise), at most 10 s in the bass, 8 s at middle C and 5 s from C6 up, faded over its last quarter (up to 2.5 s). A note held longer fades out with it.
- **Letting go:** the dampers stop a note in 0.35 s, and Salamander's key-up sound for that key (the hammer and damper falling back) plays at −34 dB, louder for a harder note.
- 16-bit FLAC, 48 kHz, stereo.

## Credits

Recordings: **Salamander Grand Piano V3** by **Alexander Holm** (https://archive.org/details/SalamanderGrandPianoV3), licensed under Creative Commons Attribution 3.0 Unported (CC BY 3.0, https://creativecommons.org/licenses/by/3.0/). Changed for music2: 8 of its 16 velocity layers kept, low-cut and cleaned of a few noises, a missing overtone restored on three notes, trimmed, shortened and faded, evened in level, retuned to equal temperament, and converted to 16-bit FLAC.

Licence: CC-BY-3.0, its full text in `LICENSE`. Anyone who shares this pack or a song's audio made with it keeps this credit.

## What was left out, and why

- Layers 3, 5, 7, 8, 10, 11, 13 and 15 (see above); F#3 plays its layer 15 for 16.
- The string-resonance releases (69 recordings) and the pedal's noises (4): they play with the sustain pedal and by how long a key was held, which a song can't do yet.
- The stretch tuning a piano tuner gives a concert grand (see Tuning).

## What music2's Sampler can't do yet

- Blend between two layers: a velocity that crosses into the next layer steps up about 1–3 dB, and a little brighter (gaps #22).
- A release for each key: a grand's top keys (F#6 up) have no dampers and ring on after you let go; here every key stops in 0.35 s.
- A key-up sound quieter the longer the key was held (SFZ's `rt_decay`).
- Hold notes with the pedal in a song, and the strings' sympathetic ring under it (gaps #24).
- Stream from disk: the 328 recordings take 606 MB of memory while a song plays it (gaps #22).
