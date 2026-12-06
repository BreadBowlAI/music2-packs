# Classic Keys

**In short:** recorded keyboard instruments from before the electric age: harpsichords, a church pipe organ, a chamber organ and an upright piano, from the Versilian Community Sample Library (CC0).

In a song: `import { harpsichord } from "@m2/classic-keys/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Velocity layers | Takes (round robin) | Keys | A held note | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Harpsichord | `harpsichord` | VCSL | 1 | 1 | D#1–G#6 | fades | 122 | 48.9 MB | 98 MB |
| Harpsichord (Lute Stop) | `harpsichord-lute` | VCSL | 1 | 2 | G1–G6 | fades | 54 | 13.5 MB | 27 MB |
| Pipe Organ | `pipe-organ` | VCSL | 1 | 1 | D#0–G6 | held (loops) | 42 | 12.9 MB | 26 MB |
| Pipe Organ (Soft) | `pipe-organ-soft` | VCSL | 1 | 1 | D#1–G7 | held (loops) | 42 | 14.9 MB | 30 MB |
| Chamber Organ | `chamber-organ` | VCSL | 1 | 1 | G1–B6 | held (loops) | 54 | 13.4 MB | 27 MB |
| Upright Piano | `upright-piano` | VCSL | 3 | 1 | A0–E7 | fades | 76 | 37.1 MB | 74 MB |
| **All** | | | | | | | | **141 MB** | **282 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole, as 32-bit
numbers (gaps #22).

## Choices

- **Harpsichord:** of VCSL's five harpsichords, the one recorded on every note of its five octaves (FF to f3, 61 notes), with the sound of each jack falling back, and the quietest noise floor (-107 dB under its notes). Its lute stop is the English (Zuckermann) one's: a different, softer colour.
- **Organs:** each recording looped in its steady part (the loop's end crossfaded into what comes before its start, so it holds without a click), and the room's own decay after the key was let go plays as a release sound.
- **Upright piano:** the Yamaha, not the Knight: the Knight's recordings hiss (noise 60 dB under the notes, against 92 dB) and spread ±10 cents, and take twice the memory. One take of its two kept. Its lowest notes are left as tuned (a piano's bass is stretched; there the measure is unsure).
- Every other recording was measured and tuned to within 5 cents of its note; silence before each trimmed (the attack kept); notes cut where they fall 54-60 dB under their peak, the harpsichords at 5 s and the piano at 7 s (faded); 16-bit.

## Credits

Recordings: the Versilian Community Sample Library (VCSL) by Sam Gossner / Versilian Studios LLC, CC0 1.0 (github.com/sgossner/VCSL). The pipe organ was sampled by Simon Dalzell of Ivy Audio (VCSL credits him and Versilian Studios). Cut, tuned, looped and mapped for music2 with `m2 pack import-sfz`.

Licence: CC0-1.0 (public domain), in `LICENSE`.

## What was left out, and why

- Harpsichords: the Flemish (38 notes, noisier), French (28 notes, noise 76 dB under), Italian (32 notes) and the English one's normal stop: the one kept is better sampled and sounds alike.
- Pipe organ: its pedal stops (11 notes each, under the manuals) and its blower noise; the Renaissance organ's 4' and 8' stops (its full stop is the chamber organ).
- Upright piano, Knight: noisy and twice the memory (see above); the Yamaha's second take of each note and its pedal noises.
- TX81Z FM piano, clavisynth and piano: music2's own FM synth (@m2/synths) makes these sounds live with every knob; recordings would add memory and no new colour.

## What the import and the Sampler couldn't keep

- Harpsichord: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (25%) follows a curve: soft notes are up to 0.6 dB louder than in SFZ
- Harpsichord (Lute Stop): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (25%) follows a curve: soft notes are up to 0.6 dB louder than in SFZ
- Upright Piano: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
