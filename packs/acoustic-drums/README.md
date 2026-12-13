# Acoustic Drums

**In short:** a real drum kit, recorded in a studio with many microphones, mixed to stereo and laid out on the General MIDI drum notes, so a song's drum notes read as in any music program. Kick, snare, hi-hat, five toms, two crashes and a ride. Every velocity layer and every take of the recording is kept, so soft notes sound soft and no two hits in a row are the same. The recordings are CC BY 4.0: credit below.

In a song: `import { kit } from "@m2/acoustic-drums/instruments";`, then `kit(lane.notes("notes"))`. Each part has an instrument of its own too (`kick`, `snare`, `hiHat`, `toms`, `cymbals`), for a track of its own in the mix.

| Word | Meaning |
|---|---|
| velocity layer | the same drum recorded hit softly, medium and hard: a harder note plays a harder recording, not only a louder one |
| take (round robin) | another recording of the same hit; the takes play in turn, so repeated notes differ like a real drummer's |
| choke | a closed hi-hat stops an open one that is still ringing, as the real hi-hat does |

## Instruments

| Instrument | Id (in code) | Plays | On disk | In memory |
|---|---|---|---|---|
| Acoustic Kit | `kit` | every note below | 50.9 MB | 462 MB |
| Acoustic Kick | `kick` | 36 | 2.3 MB | 29 MB |
| Acoustic Snare | `snare` | 37, 38, 40 | 6.6 MB | 56 MB |
| Acoustic Hi-Hat | `hi-hat` (`hiHat`) | 42, 44, 46, 22, 23 | 13.3 MB | 78 MB |
| Acoustic Toms | `toms` | 41, 43, 45, 47, 48, 50 | 7.9 MB | 119 MB |
| Acoustic Cymbals | `cymbals` | 49, 57, 51, 53 | 20.8 MB | 181 MB |

All six play the same recordings at the same levels, so the kit split over five tracks sounds exactly like the whole kit on one (measured: the two renders differ by less than -130 dBFS). "In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22). A song that uses the kit and a part holds the recordings once.

## The notes

| Note | Name in music2 | Plays | Velocity layers | Takes |
|---|---|---|---|---|
| 36 | C2 | kick (22-inch) | 5 | 10 |
| 37 | C#2 | side stick (cross-stick) | 1 | 10 |
| 38 | D2 | snare, centre hit | 5 | 10 |
| 40 | E2 | a second snare, centre hit (the recording has no rimshot) | 5 | 10 |
| 42 | F#2 | hi-hat closed | 3 | 10 |
| 44 | G#2 | hi-hat foot (pedal) | 1 | 10 |
| 46 | A#2 | hi-hat open | 3 | 10 |
| 22 | A#0 | hi-hat tight (closed hard) | 3 | 10 |
| 23 | B0 | hi-hat half open | 3 | 10 |
| 50 | D3 | tom 1, 10-inch (the same tom as 48) | 3 | 10 |
| 48 | C3 | tom 1, 10-inch | 3 | 10 |
| 47 | B2 | tom 2, 12-inch | 3 | 10 |
| 45 | A2 | tom 3, 13-inch | 3 | 10 |
| 43 | G2 | tom 4, 14-inch | 3 | 10 |
| 41 | F2 | tom 5, 16-inch floor tom | 3 | 10 |
| 49 | C#3 | crash 1 (left) | 3 | 10 |
| 57 | A3 | crash 2 (right) | 3 | 10 |
| 51 | D#3 | ride, played on its bow | 3 | 10 |
| 53 | F3 | ride bell | 1 | 10 |

- **Velocity**: on the snare, 0.2 to 0.35 is a ghost note, 0.8 to 0.9 a backbeat, 1 the hardest hit. Drums with five layers change layer at 0.22, 0.42, 0.61 and 0.81; those with three at 0.34 and 0.67.
- **Hi-hat**: closed (42), foot (44) and tight (22) stop an open (46) or half-open (23) hat that is ringing, in 4 ms. Put the closing note where the drummer closes the hat.
- 22 and 23 are where EZdrummer and Superior Drummer put their extra hi-hat sounds; General MIDI has no half-open hat.
- The kit is set out as the drummer sees it: hi-hat and crash 1 on the left; ride, crash 2 and the floor tom on the right; the toms from left (high) to right (low). Kick and snare are in the middle.

## How it was made

From Wilkinson Audio's Naked Drums, in its SFZ edition, recorded with many microphones (inside the kick and a sub-kick in front of it, two on top of the snare and one under it, one on each tom, the hi-hat and the ride, a pair over the kit, a close room, a far room pair, a mid-side room pair, and a wide pair for the cymbals), 44.1 kHz, 24-bit.

- **One stereo file per hit.** For every hit (each layer, each take), the microphones were added up as the library's own stereo SFZ sets them (its levels, and its pans for the close microphones), with three changes for a clean pop sound: the far room 4 dB down and the mid-side room 2 dB down (the room is still heard), the hi-hat's own microphone 6 dB up (crisper hats), and the overheads' left side 0.7 dB down and right side 0.7 dB up, so the snare sits in the middle (the tight and foot hats' overheads moved a little to the left, so every hi-hat sound comes from the same place).
- **Polarity and timing.** Each close microphone was checked against the overheads: flipped or not, and moved 0 to 3.5 ms, the low end (40 to 800 Hz) of the sum measured each way. The recordings were already right: on the kick and the snares, flipping a close microphone loses 2 to 6 dB of low end and no move gains more than half a dB; on the toms, flipping loses up to 2.3 dB (tom 4 is a toss-up, within 0.3 dB). They are left as recorded.
- **The kick 3 dB up** against the rest of the kit, which the library balances as an acoustic kit sounds in the room: for pop.
- **Tuning.** Toms 3 and 4 are lowered by 2 semitones and by 0.7 of a semitone, as the library's SFZ does, so the five toms step down evenly. It is done in the files.
- **Cleaned up.** 48 kHz (high-quality resampling), 16-bit FLAC. Each file starts on its hit (a 0.08 ms fade-in, so it can't click) and ends with a fade to silence where it has fallen 60 dB, or at its longest: kick 1.5 s, snares 1.8 s, toms 2.2 s, closed hats 0.7 to 1 s, open hat 3 s, crashes 5 s, ride 4.5 s.
- **Velocity.** The library recorded each layer at nearly the same level and leaves loudness to its player. Here the level follows the velocity in a straight line, and each layer starts 2 dB (five layers) or 2.5 dB (three) above where the layer under it ends, so no step jumps out. The takes of a layer were moved 60 % of the way to their mean loudness: they still differ a little, as a drummer's hits do, but a harder note is always louder.
- **Level.** A 16-bar pop groove plays at about -24 LUFS with its peaks under -3 dBFS; a full-strength snare hit peaks near -4.6 dBFS. Drums peak higher than other instruments for the same loudness, so the peak rule sets the level, not the other packs' -22 LUFS.

## Credits

The recordings: **Naked Drums**, © Wilkinson Audio 2016, made into SFZ (with FLAC samples) by kinwie, https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums (commit 407732a548606ac715ad8f3fbac63d9f4df77c0d), licensed under the Creative Commons Attribution 4.0 International License, https://creativecommons.org/licenses/by/4.0/. Its full text is in `LICENSE`. As that licence says, the recordings come as they are, without warranties.

Changed by music2: the microphones mixed down to one stereo file per hit, as described above; resampled to 48 kHz and 16 bits; two toms retuned as the library's SFZ retunes them; the files trimmed and faded; the levels of the layers and takes set; the notes laid out on the General MIDI drum map. Wilkinson Audio and kinwie don't endorse this pack.

Licence: CC-BY-4.0. A song or game that shares this pack's sound must credit the recordings, for example: "Drums: Naked Drums by Wilkinson Audio (CC BY 4.0)".

## What was left out, and why

- The splashes, the chinas, the crashes' bells and the cymbal chokes (a hand grabbing the cymbal): not part of a pop kit, and they would add about 80 MB of memory.
- The hi-hat played on its edge, and the hi-hat's opening moved by a pedal controller (the library's "variable" mode): music2's Sampler reads no controller.
- A rimshot: the library has none, so 40 plays its second snare.
- A choke that lets the room ring on: a closed hat stops the open one in 4 ms, its room sound with it (music2's Sampler has one fade for a choke; the library's SFZ fades the rooms over 0.2 to 0.5 s).
- Each microphone as its own sound: the kit is mixed to stereo, so its room or overheads can't be turned up on their own.
