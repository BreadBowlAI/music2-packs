# Mallets

**In short:** recorded mallet instruments for music2: a marimba, a xylophone, a vibraphone, a glockenspiel,
tubular bells, a celesta and a steel pan. Real instruments, recorded, from three free libraries (CC0 and public
domain). 7 instruments, 209 MB on disk, about 418 MB in memory
when every one is open.

In a song: `import { marimba, steelPan } from "@m2/mallets/instruments";` (each instrument is named by its id in
camelCase: `marimba`, `xylophone`, `vibraphone`, `glockenspiel`, `tubularBells`, `celesta`, `steelPan`).

## Instruments

| Instrument | In code | Recorded from | Notes recorded | Keys it plays | Velocity layers | Takes (played in turn) | When a note ends | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|---|
| Marimba | `marimba` | VCSL | 10, F2 to C7 | C2 to D7 | 3 (soft, medium, loud) | 1 | rings out | 30 | 14.4 MB | 29 MB |
| Xylophone | `xylophone` | VCSL | 8, G4 to C8 | E4 to D8 | 2 (pp, ff) | 1 | rings out | 16 | 3.0 MB | 6 MB |
| Vibraphone | `vibraphone` | VCSL | 11, F3 to E6 | D3 to G6 | 4 (soft mallets ×2, hard mallets ×2) | 1 | damped over 1.2 s | 44 | 48.6 MB | 97 MB |
| Glockenspiel | `glockenspiel` | VCSL | 7, G5 to C8 | E5 to D8 | 3 (soft, medium, loud) | 1 | rings out | 18 | 12.9 MB | 26 MB |
| Tubular Bells | `tubularBells` | VCSL | 11, C4 to F5 | A#3 to G5 | 2 (soft, loud) | 1 | damped over 2.5 s | 22 | 38.5 MB | 77 MB |
| Celesta | `celesta` | A Sampled Celesta | 48, C4 to C8 | A3 to C8 | 1 (one) | 1 | damped over 0.4 s | 49 | 35.3 MB | 71 MB |
| Steel Pan | `steelPan` | jSteelDrum v2 | 24, C4 to B5 | A3 to E6 | 5 (5 zones, as its maker mapped them) | 2 | rings out | 215 | 56.2 MB | 112 MB |
| **All** | | | | | | | | | **209 MB** | **418 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22).
"Rings out": the note plays to its natural end whatever its length, as on the real instrument. "Damped": the note
rings while it is held (or while the sustain pedal is down) and fades when it ends, as a damper pedal stops it.

## How each one plays

- **Marimba:** VCSL's concert marimba, played with outrigger mallets: 10 notes over five octaves, each soft, medium
  and loud (the harder, the brighter, as on the real one). Keys C2 to D7; C2 to E2 are F2 played lower. A note
  rings out (a marimba has no damper).
- **Xylophone:** VCSL's xylophone with medium mallets, the usual orchestral sound: 8 notes, pp and ff. Recorded
  about 15 cents sharp (an orchestra's A = 444 Hz); every bar is tuned to A = 440 here. It plays where it sounds
  (an octave above its written notes): F4 to C8, keys E4 to D8.
- **Vibraphone:** VCSL's vibraphone with the motor off: 11 notes, F3 to E6, four layers: soft mallets played softly
  and harder, then hard mallets played medium and hard, so playing harder sounds brighter. A note rings while it is
  held and fades over 1.2 s when it ends, as when the player lifts the damper pedal a little late; a MIDI sustain
  pedal holds the bars as the real pedal does. **No motor:** the recordings have no vibrato (the vibraphone's
  spinning fans); a tremolo effect after it gives one. A note rings 7 s at most (fading over its last 2 s).
- **Glockenspiel:** VCSL's glockenspiel: 6 notes, soft, medium and loud. It sounds two octaves above its written
  notes and plays where it sounds, G5 to C8 (keys E5 to D8). Recorded 8 to 24 cents sharp (more at the top);
  every bar is tuned. The loud layer has G#7 where the others have G7; each layer maps its own notes.
- **Tubular bells:** VCSL's Tubular Bells 2: the 11 white bells C4 to F5, soft and loud; black keys are the bell a
  semitone away. A bell's pitch is its strike note, which sits an octave under its 4th partial: measured so, a
  bell named C4 sounds C4 (the first round's VCSL build put them an octave high). A note rings while held and
  2.5 s more, as the player lets the damper up; it rings 10 s at most (fading over its last 3 s).
- **Celesta:** Neil Bickford's Mustel celesta, its tuned, denoised mix: 48 notes C4 to C8, one layer. A note
  rings while held and is damped over 0.4 s when it ends, as the celesta's felt dampers do; the key coming up
  knocks softly (36 dB under a note, as its maker set it). F5 is F#5 played a semitone down (the real F5 chimes,
  so its maker left it out). Recorded about 9 cents sharp on most notes; each is tuned. One layer, so velocity
  changes its level only.
- **Steel pan:** Jeff Learman's hand-made Trinidad tenor pan: 24 notes C4 to B5, five velocity zones as he mapped
  them (1-40, 41-64, 65-88, 89-112, 113-127), two takes of each played in turn: of the 2 to 4 he recorded, the two
  nearest their median loudness, then matched in level (he made every file as loud as it goes, so a weak hit would
  stick out). A note rings out. Each recording is tuned to its note (the pan's own tuning is up to 27 cents off on
  some notes). C6 to E6 are B5 played higher (he left out the pan's innermost notes); A3 to B3 are C4 played lower.
  His files end in their noise: each is faded out here.

## How it was made

- **From the recordings**, one SFZ for each instrument, written by a script (`tools/build.py` in music2's
  instruments work folder), then `m2 pack import-sfz`, then put into this pack with what the import can't know
  (description, tags, mode, release, velocity, voices, level).
- **Pitch:** every recording's pitch was measured (bars, plates and pans by their fundamental; tubular bells by
  their strike note) and each recording more than 1.5 cents off its note is tuned back with its region's `tune`.
- **Starts and ends:** the silence before each note is cut (2 ms kept, faded in; a file that starts on the sound
  is faded in over 0.5 ms, so no note clicks); its tail is cut where it has faded 60 dB or reached the
  recording's noise, and faded out (100 ms, or longer where a note is cut at its most).
- **Levels:** each note of a layer is moved halfway to the layer's average loudness (at most 6 dB), so a melody
  across the keys stays even; the velocity layers keep 3 to 5 dB apart, as music2's grand piano (4 to 5.5 dB)
  does. Each instrument's `level` makes the demo phrase play at about -22 LUFS with peaks under -3 dBFS, as
  the other recorded packs.
- **Files:** 16-bit WAV (TPDF dither) at each recording's own rate (44.1 kHz; the celesta 48 kHz), stereo; each
  made as loud as 16 bits allow, its region's `volume` giving its level back.

## Credits

- **VCSL** (marimba, xylophone, vibraphone, glockenspiel, tubular bells): the Versilian Community Sample Library by
  **Sam Gossner / Versilian Studios LLC**, <https://github.com/sgossner/VCSL>. CC0 1.0. Its marimba, xylophone,
  glockenspiel and tubular bells include the same recordings as VSCO 2 Community Edition's.
- **A Sampled Celesta** (celesta) by **Neil Bickford**, <https://gitlab.com/echoparallax/a-sampled-celesta>
  (commit 934c7fd6, "Celesta Tuned Denoised Mix"). Its audio is CC0 1.0 (its code MIT, not used here).
- **jSteelDrum v2** (steel pan) by **Jeff Learman**, <https://github.com/sfzinstruments/jlearman.SteelDrum>
  (commit dc15a36). The Unlicense: public domain.

Thank you all. music2's contributors cut, tuned, levelled and mapped them; that work is CC0 1.0 too.

## Licence

`license = "CC0-1.0"`. `LICENSE` holds CC0 1.0 (VCSL, the celesta, and this pack's own work) and The Unlicense
(the steel pan's recordings, public domain: it lets anyone use, change and share them, so they can be shared
here under CC0).

## What was left out, and why

- **VSCO 2 Community Edition's marimba, xylophone, glockenspiel and tubular bells** (in the first round's
  `@m2/orchestral-percussion`): they are the same recordings, byte for byte, as one layer of VCSL's (its loud
  marimba, its medium-mallet ff xylophone, its medium glockenspiel, 3 of its loud bells), so VCSL's, with all
  their layers, are used. VSCO's vibraphone is one note.
- **Xylophone with soft or hard mallets:** one mallet is kept (medium, the usual orchestral sound), so velocity is
  how hard it is played, not which mallet.
- **VCSL's other bells:** Tubular Bells 1 (9 notes, noisy, uneven layers); the bowed vibraphone.
- **Music box and crotales:** no recording with a licence that allows a pack was found.
- **Celesta:** its pedal and creak noises (the Sampler has no pedal sounds), and the second and third takes of
  some notes (only in its raw recordings, not denoised).
- **Steel pan:** the 3rd and 4th takes of some notes (memory: the two most alike are kept).
- **A marimba or vibraphone with every note recorded** (University of Iowa's): its terms aren't CC0 or CC-BY by
  name.

## What the import and the Sampler couldn't keep

- No blend between velocity layers (gap #22): a layer changes at its velocity's edge. The steel pan's maker
  blends his five; here they meet at the same edges without a blend.
- Takes play in turn, each key its own count (`turns = "key"`); the steel pan's maker plays his at random.
- Marimba: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Xylophone: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Vibraphone: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Glockenspiel: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Tubular Bells: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Celesta: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (75%) follows a curve: soft notes are up to 3.5 dB louder than in SFZ
- Steel Pan: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
