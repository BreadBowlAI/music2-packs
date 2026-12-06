# Strings

**In short:** The orchestra's strings: violin, viola and cello sections, a solo violin, a double bass and a harp. Recorded instruments for music2, from VSCO 2 Community Edition (CC0: free for any use).
Each articulation is its own instrument (the Sampler has no key switches). 13 instruments, 148 MB on disk, about 297 MB in memory when every one is open.

In a song:

```ts
import { violinsSustain, violinsShort } from "@m2/strings/instruments";
```

## What's in it

| Instrument | In code | Plays | Notes | Velocity layers | Takes (round robin) | Recordings | Size on disk | In memory | Mezzo-forte note |
|---|---|---|---|---|---|---|---|---|---|
| Violins (sustain) | `violinsSustain` | held notes, looped | F3 to E6 | 2 | 1 | 22 | 15.6 MB | 31.2 MB | -20 LUFS |
| Violins (short) | `violinsShort` | short notes, played whole | F3 to E6 | 2 | 2 | 44 | 7.0 MB | 14.0 MB | -20 LUFS |
| Violins (pizzicato) | `violinsPizzicato` | short notes, played whole | F3 to E6 | 2 | 1 | 22 | 3.4 MB | 6.7 MB | -22 LUFS |
| Violas (sustain) | `violasSustain` | held notes, looped | A#2 to E6 | 2 | 1 | 26 | 16.2 MB | 32.3 MB | -20 LUFS |
| Violas (short) | `violasShort` | short notes, played whole | A#2 to E6 | 2 | 2 | 48 | 7.2 MB | 14.4 MB | -20 LUFS |
| Violas (pizzicato) | `violasPizzicato` | short notes, played whole | A#2 to E6 | 2 | 1 | 23 | 3.8 MB | 7.6 MB | -20 LUFS |
| Cellos (sustain) | `cellosSustain` | held notes, looped | A#1 to G5 | 2 | 2 | 27 | 16.4 MB | 32.8 MB | -21 LUFS |
| Cellos (short) | `cellosShort` | short notes, played whole | A#1 to G5 | 2 | 2 | 52 | 12.1 MB | 24.2 MB | -20 LUFS |
| Cellos (pizzicato) | `cellosPizzicato` | short notes, played whole | A#1 to G5 | 2 | 1 | 26 | 7.8 MB | 15.7 MB | -20 LUFS |
| Solo Violin (sustain) | `soloViolinSustain` | held notes, looped | F3 to D7 | 2 | 1 | 30 | 18.1 MB | 36.2 MB | -20 LUFS |
| Double Bass (sustain) | `doubleBassSustain` | held notes, looped | D1 to C#4 | 2 | 1 | 28 | 16.6 MB | 33.2 MB | -20 LUFS |
| Double Bass (pizzicato) | `doubleBassPizzicato` | short notes, played whole | D1 to C#4 | 2 | 1 | 20 | 8.0 MB | 16.1 MB | -20 LUFS |
| Harp | `harp` | struck or plucked, rings out | D1 to G7 | 1 | 1 | 23 | 16.3 MB | 32.6 MB | -21 LUFS |

## How it was made

- **From VSCO 2 CE's recordings**, by a script that reads each file's name (note, velocity layer, take) and writes an SFZ for each instrument, then `m2 pack import-sfz`, then the instruments put in one pack.
- **Pitch:** every recording's pitch was measured (its harmonics; bars by their strongest partial; timpani by their principal mode) and set as its root note; a recording more than 5 cents off its note is tuned back with the region's `tune`. Each instrument plays where it sounds (the glockenspiel plays G5 to C8, as it sounds, not as it's written).
- **Keys:** every note between two recordings is played by the nearest one (a tie goes to the higher one, played down), and each end goes 2 notes past the last recording.
- **Held notes:** a loop was found in each held recording (both ends where the sound matches in shape and level, away from accents) and a crossfade written into the file before the loop's end, so it holds as long as the key does, with no click at the seam. When the key is let go it fades over the instrument's release (strings 0.4 s, solo violin 0.3 s, double bass 0.5 s, brass 0.2 to 0.25 s, woodwinds 0.2 s).
- **Short and struck notes** play whole whatever the note's length (oneshot), trimmed where their room sound has faded.
- **Files:** 16-bit WAV at 44.1 kHz (the recordings' own rate), stereo; each trimmed of the silence before it (the attack kept whole) and faded at its end, then made as loud as 16 bits allow, its region's `volume` giving its level back.
- **Levels:** a mezzo-forte note (velocity 80) of every instrument is about as loud, about -20 LUFS on its own (the level each instrument's `level` sets: the table's last column). Some are quieter on purpose: a note at full velocity must stay under -2 dBFS and a three-note chord at velocity 0.8 must not clip, and loud brass, timpani and some short notes have sharp peaks, so they sit 2 to 12 dB lower: turn their `level` up if they are too quiet in a mix. Each note is moved halfway to its layer's average loudness (at most 6 dB), so a melody across the range stays even. Velocity layers keep 3 to 6 dB apart; within a layer velocity changes the level too.

## Credits

Recordings: **VS Chamber Orchestra: Community Edition (VSCO 2 CE)** by **Versilian Studios**: recorded by **Sam Gossner** and Simon Dalzell, sample cutting by Elan Hickler / Soundemote. <https://github.com/sgossner/VSCO-2-CE>, <http://vis.versilstudios.net/vsco-community.html>. Released under CC0 1.0 (in `LICENSE`): anyone may use them for anything. Thank you, Versilian Studios.

Prepared for music2 (looped, tuned, levelled) by music2's contributors; this pack is CC0 1.0 too.

## What it leaves out

- **Violins (tremolo)**: the fourth articulation a section plays, after sustain, short and pizzicato.
- **Violas (tremolo)**: the fourth articulation a section plays, after sustain, short and pizzicato.
- **Cellos (tremolo)**: the fourth articulation a section plays, after sustain, short and pizzicato.
- **Solo Violin (short)**: a solo violin's spiccato is rare.
- **Solo Violin (pizzicato)**: a solo violin's pizzicato is rare.
- **Double Bass (short)**: memory; Cellos (short) reach down to A#1, most of its range.
- These six are left out to keep the pack under 300 MB in memory (the Sampler holds every recording whole, gap #22). VSCO 2 CE has them; a later version can add them once recordings stream from the disk.
- The pizzicato instruments play one take a note (VSCO has two): memory again. The short notes keep both takes.
- No legato between notes, no crossfade between velocity layers, no key switches (gap #22).

## What the import said

- Violins (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Violins (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Violins (pizzicato): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Violas (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Violas (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Violas (pizzicato): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Cellos (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Cellos (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Cellos (pizzicato): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Solo Violin (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Double Bass (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Double Bass (pizzicato): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Harp: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (80%) follows a curve: soft notes are up to 4.2 dB louder than in SFZ
