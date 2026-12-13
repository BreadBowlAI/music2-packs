# Guitars

**In short:** guitars recorded note by note, so they sound like the real instruments: a steel-string acoustic, a nylon-string classical guitar, a clean electric guitar, a 12-string made from the steel-string, a 6-string banjo and a tenor ukulele. Every recording is CC0.

Since 0.1.1 the recordings are FLAC, which is lossless: the very same samples as 0.1.0's WAV files, so a
song plays the same sound, to the bit, from a download a quarter the size (39 MB, from 167 MB).

In a song: `import { steelGuitar } from "@m2/guitars/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Notes | Velocity layers | Takes (round robin) | Release sounds | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Steel-String Guitar | `steel-guitar` | Meta Steel Guitar | D2–D#6 (45 recorded) | 3 | 1 | no | 135 | 15.8 MB | 120 MB |
| Nylon Guitar | `nylon-guitar` | Meta Nylon Guitar | D2–D6 (44 recorded) | 3 | 1 | no | 132 | 10.8 MB | 90 MB |
| Electric Guitar | `electric-guitar` | FreePats Electric Guitar FSBS (clean) | B1–D#6 (19 recorded) | 2 | 2 | no | 51 | 9.3 MB | 103 MB |
| 12-String Guitar | `twelve-string-guitar` | Meta Steel Guitar (doubled) | D2–D#6 (45 recorded) | 3 | 1 | no | 135 (the steel-string guitar's recordings) | 15.8 MB | 120 MB |
| Banjo | `banjo` | ganjo (itsclipping) | D2–D5 (27 recorded) | 2 | 2 | no | 78 | 1.2 MB | 11 MB |
| Ukulele | `ukulele` | FreePats Ukulele | A#3–D6 (13 recorded) | 2 | 1 | no | 26 | 1.7 MB | 10 MB |
| **All** | | | | | | | | **39 MB** | **333 MB** |

"Notes" is the keys an instrument plays, and how many notes were recorded: the rest play the nearest recording,
higher or lower. "On disk" is the FLAC files' size. "In memory" is what music2 holds while a song plays the instrument: every recording decoded whole,
as 32-bit numbers (gaps #22). The total counts a recording two instruments share once.

## How they were made

Each instrument is a generated SFZ, imported with `m2 pack import-sfz`, then set by hand. For every recording
kept: its pitch measured and its region retuned when more than 2 cents off (the nylon guitar's B and high E
strings were about 20 cents flat, the banjo about a quarter tone sharp); its start moved to its attack (the Meta
recordings have 20 to 50 ms of a pick touching the string before it, which made notes late: now under 10 ms), its
first 1.5 ms faded in, so it starts without a click; the few clicks inside recordings filled from the sound around them; its tail cut where it has fallen about 42 dB (6 s at most), the
end faded out; its level evened out across the keyboard (a smooth curve, so no note jumps out), and each velocity
layer placed so it meets the next with a step of under 2.5 dB, velocity adding the rest; 16-bit, mono where the
two channels were nearly the same (all but the electric guitar); kept as FLAC since 0.1.1 (WAV before).

Velocity changes the tone as well as the level: each layer is a recording played that hard. The banjo and the
ukulele were recorded at one dynamic only, so their soft layer is the same recording through a gentle low-pass,
as a softer pluck has fewer high harmonics.

The steel-string and nylon guitars play each note on one string, the one a guitarist plays it on in first
position (Meta's own map). The 12-string is the steel-string's recordings, doubled as a 12-string is strung: it
plays the same files, so a song with both holds them once.

To strum, start a chord's notes 15 to 25 ms apart, low to high (a down-strum) or high to low (an up-strum): notes
that start together sound like a keyboard.

## Credits

- Steel-string guitar: Meta Steel Guitar, from Meta Open Sound by Meta Platforms, Inc.: https://github.com/facebookincubator/Meta-open-sound (release meta-steel-guitar-v1.0.0). CC0 1.0.
- Nylon guitar: Meta Nylon Guitar, from Meta Open Sound by Meta Platforms, Inc.: https://github.com/facebookincubator/Meta-open-sound (release meta-nylon-guitar-v1.0.0). CC0 1.0.
- Electric guitar: FreePats, "Electric Guitar FSBS (clean)", release 2026-08-07: https://freepats.zenvoid.org/ElectricGuitar/clean-electric-guitar.html. CC0 1.0.
- Banjo: "ganjo", an SX 6-string guitar banjo recorded, edited and mapped by itsclipping: https://github.com/sfzinstruments/ganjo (release v1.000). CC0 1.0.
- Ukulele: FreePats, "Ukulele", recorded by Mateusz Dąbrowski from a Flight Fireball tenor ukulele, release 2026-08-11: https://freepats.zenvoid.org/GuitarFamily/ukulele.html. CC0 1.0.

Licence: CC0-1.0 (public domain): every recording here is CC0, in `LICENSE`. No credit is required; it is given anyway.

## What was left out, and why

- A mandolin, a 5-string banjo and a 12-string recording: none was found with a licence that allows a pack (CC0 or CC-BY).
- The ukulele's chuck (a strum into damped strings): its file in the FreePats archive uses a compression filter the tools here can't read.
- Round robin for the Meta guitars and the ukulele: one take of each note was recorded.
- 2 of the electric guitar's 4 takes of each hard note, and 3 of 4 soft ones (memory); the ganjo's other takes (up to 11 of a note; the two steadiest in pitch are kept).
- Choke groups by string (a new note on a string stopping the last one, as the Meta SFZs have it): with one fixed string for each note, a chord or an arpeggio with two notes on one string would cut its own notes.

## What the import and the Sampler couldn't keep

- Steel-String Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Nylon Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Electric Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- 12-String Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Banjo: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Ukulele: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
