# Basses

**In short:** basses recorded note by note, so they sound like the real instruments: a bass guitar (a hollow-body bass played with the fingers, warm and full), a bright solid-body bass played with the fingers, an electric bass played with a pick, and an upright (double) bass played pizzicato, all from Karoryfer Samples (CC0).

Since 0.1.1 the recordings are FLAC, which is lossless: the very same samples as 0.1.0's WAV files, so a
song plays the same sound, to the bit, from a download a fifth the size (40 MB, from 201 MB).

In a song: `import { bassGuitar } from "@m2/basses/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Notes | Velocity layers | Takes (round robin) | Release sounds | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Bass Guitar | `bass-guitar` | Karoryfer Black And Blue Basses (darkblack) | A#0–G4 (42 recorded) | 3 | 2 | yes | 294 | 13.8 MB | 157 MB |
| Bright Bass | `bright-bass` | Karoryfer Fashionbass | B0–B4 (16 recorded) | 4 | 2 | yes | 160 | 9.0 MB | 78 MB |
| Pick Bass | `pick-bass` | Karoryfer Black And Blue Basses (babyblue) | A#0–F#4 (41 recorded) | 2 | 2 | no | 164 | 13.6 MB | 116 MB |
| Upright Bass | `upright-bass` | Karoryfer Meatbass (pizzicato) | G0–D4 (14 recorded) | 4 | 2 | no | 112 | 3.3 MB | 50 MB |
| **All** | | | | | | | | **40 MB** | **401 MB** |

"Notes" is the keys an instrument plays, and how many notes were recorded: the rest play the nearest recording,
higher or lower. "On disk" is the FLAC files' size. "In memory" is what music2 holds while a song plays the instrument: every recording decoded whole,
as 32-bit numbers (gaps #22). The total counts a recording two instruments share once.

## How they were made

Each instrument is a generated SFZ, imported with `m2 pack import-sfz`, then set by hand. For every recording
kept: its pitch measured and its region retuned when more than 2 cents off (over the loud first half second: low
notes glide down a few cents as they ring); its start moved to its attack (the Black And Blue recordings have 10 to
25 ms of a finger or pick touching the string first, which made notes late: now under 10 ms), its first 1.5 ms faded
in, so it starts without a click; takes with a glitch in them passed over for clean ones; its tail cut at 3.2 to 4 s and the last second faded out
(the upright has fallen about 35 dB there, the bright bass about 20, the bass guitar and the pick bass (Black And
Blue), which ring longest, 15 dB: a note held longer fades away early); its level evened out across the keyboard, and each velocity layer placed so it
meets the next with a step of under 2 dB, velocity adding the rest; 16-bit, mono (they were recorded mono, or
nearly), at their own 44.1 kHz; kept as FLAC since 0.1.1 (WAV before).

Velocity changes the tone as well as the level: each layer is a recording played that hard. Each note has two
takes that take turns, so a repeated note doesn't sound like a machine. The bass guitar and the bright bass play
the string's own sound as you let go of a key (a release sound), as their SFZs do.

Start with the Bass Guitar: it is full from its lowest note up. The Bright Bass's recordings have a weak low end
(each note's lowest harmonic 10 to 20 dB under the next ones) and a sharp pluck, 6 to 10 dB over the note: good for
funk, cutting through a busy mix; for a full sound, add EQ under 110 Hz (`@m2/mixing`'s eq).

The recordings are dry, straight from the bass (the upright from a microphone): add an amp or a compressor from
`@m2/effects` to taste.

## Credits

- Bass guitar (a hollow-body bass) and pick bass: Karoryfer Samples, "Black And Blue Basses" (darkblack and babyblue): https://github.com/sfzinstruments/karoryfer.black-and-blue-basses (release v1.002). CC0 1.0.
- Bright bass: Karoryfer Samples, "Fashionbass", a Killer KB-Simmony bass played and mapped by D. Smolken: https://github.com/sfzinstruments/karoryfer.fashionbass (release v1.001). CC0 1.0 (the repository's LICENSE, and Karoryfer's free samples page: "All our free sample libraries are under a Creative Commons Zero license").
- Upright bass: Karoryfer Samples, "Meatbass", a 1958 Otto Rubner double bass played and mapped by D. Smolken (Drogomir Smolken), recorded by Ludwik Zamenhof: https://github.com/sfzinstruments/karoryfer.meatbass (release v1.001). CC0 1.0.

Licence: CC0-1.0 (public domain): every recording here is CC0, in `LICENSE`. No credit is required; it is given anyway.

## What was left out, and why

- Slap bass: no recording with a licence that allows a pack (CC0 or CC-BY) was found.
- Sneakybass (the same double bass, very quiet, every note) as the upright's softest layer: it was recorded another night, with much more rumble under the note and a darker top, so it doesn't blend with Meatbass's softest layer.
- The bright bass's mf layer (between its p and f, and like its f), its F#0, A0 and C1 (on a slackened string: they glide down 60 to 90 cents as they ring) and 1 of 3 takes; the bass guitar's mp layer (it sounds like p), 2 of 4 takes, and its ghost, staccato and behind-the-bridge notes; the pick bass's extra low notes (fake_det, fake_ntp) and 2 of 4 (f) and 6 of 8 (ff) takes; the upright's 2 of 4 takes, its arco (bowed) notes and its percussive noises.
- Karoryfer's filter, vibrato, unison and swell controls: the Sampler has no filter or LFO; each needs a controller moved.

## What the import and the Sampler couldn't keep

- Bass Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Bright Bass: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Pick Bass: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
- Upright Bass: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (60%) follows a curve: soft notes are up to 2.2 dB louder than in SFZ
