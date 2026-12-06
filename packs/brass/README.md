# Brass

**In short:** The orchestra's brass: trumpet, French horn, trombone and tuba. Recorded instruments for music2, from VSCO 2 Community Edition (CC0: free for any use).
Each articulation is its own instrument (the Sampler has no key switches). 9 instruments, 92 MB on disk, about 184 MB in memory when every one is open.

In a song:

```ts
import { trumpetSustain, trumpetShort } from "@m2/brass/instruments";
```

## What's in it

| Instrument | In code | Plays | Notes | Velocity layers | Takes (round robin) | Recordings | Size on disk | In memory | Mezzo-forte note |
|---|---|---|---|---|---|---|---|---|---|
| Trumpet (sustain) | `trumpetSustain` | held notes, looped | D#3 to D6 | 2 | 1 | 20 | 10.4 MB | 20.8 MB | -20 LUFS |
| Trumpet (short) | `trumpetShort` | short notes, played whole | D#3 to D6 | 3 | 2 | 66 | 8.6 MB | 17.2 MB | -26 LUFS |
| Trumpet (muted) | `trumpetMuted` | held notes, looped | G#3 to B5 | 2 | 1 | 16 | 9.1 MB | 18.1 MB | -20 LUFS |
| French Horn (sustain) | `frenchHornSustain` | held notes, looped | G1 to G5 | 3 | 1 | 27 | 14.6 MB | 29.1 MB | -25 LUFS |
| French Horn (short) | `frenchHornShort` | short notes, played whole | G1 to G5 | 3 | 2 | 54 | 7.2 MB | 14.4 MB | -23 LUFS |
| Trombone (sustain) | `tromboneSustain` | held notes, looped | G#1 to G4 | 3 | 1 | 31 | 15.5 MB | 31.0 MB | -27 LUFS |
| Trombone (short) | `tromboneShort` | short notes, played whole | G#1 to G4 | 4 | 2 | 55 | 7.4 MB | 14.7 MB | -31 LUFS |
| Tuba (sustain) | `tubaSustain` | held notes, looped | D#1 to E4 | 3 | 1 | 23 | 11.3 MB | 22.6 MB | -27 LUFS |
| Tuba (short) | `tubaShort` | short notes, played whole | G#1 to E4 | 2 | 4 | 64 | 8.2 MB | 16.4 MB | -20 LUFS |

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

- French horn: VSCO 2 CE has no horn recordings between C4 and D5, so those notes are C4 or D5 played up to 7 notes away.
- Trumpet with vibrato, the Harmon mute, the French horn's mute and the trombone with vibrato: rarer, left out.
- VSCO 2 CE's second, older trombone set (Old Trombone): the tenor trombone covers it.
- No legato, no crossfade between velocity layers, no key switches (gap #22).

## What the import said

- Trumpet (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- Trumpet (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Trumpet (muted): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
- French Horn (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- French Horn (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Trombone (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Trombone (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (50%) follows a curve: soft notes are up to 1.6 dB louder than in SFZ
- Tuba (sustain): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Tuba (short): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (70%) follows a curve: soft notes are up to 3.0 dB louder than in SFZ
