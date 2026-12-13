# Sources for @m2/grand-piano 0.2.0

**In short:** where the grand piano's recordings come from, their licence (read at the source), the
sha256 of each download, and what each holds. Written 2026-12-13 by the piano agent. Nothing
downloaded was run; each archive sits in its own folder under `/home/jerry/m2-runs/launch/pop/sources/`.

## Salamander Grand Piano V3, 48 kHz 24-bit (used)

| | |
|---|---|
| Folder | `/home/jerry/m2-runs/launch/pop/sources/salamander-v3-48k/` (extracted in `x/`) |
| From | https://archive.org/details/SalamanderGrandPianoV3, file `SalamanderGrandPianoV3_48khz24bit.tar.bz2` |
| Bytes | 1448107335 |
| sha256 | `04a4442f2432d846f7a6aaf7156e83e06a84342f4d7475e6e070587b3b28ef21` |
| sha1 | `90dfa11fa1f812a1cd956f38e66bc82820c918aa` (matches archive.org's own) |
| Author | Alexander Holm (2011; V3 changelog: "Retuned version by Markus Fiedler" is only a second SFZ file's tune values, not used) |
| Licence | **CC BY 3.0 Unported.** archive.org's item: `licenseurl http://creativecommons.org/licenses/by/3.0/`; the archive's own `README`: "Licence: CC-by http://creativecommons.org/licenses/by/3.0/ Author: Alexander Holm". Full text: `cc-by-3.0-legalcode.txt` (sha256 `e6bc9e9c474700b708f568bac9e5a8a9bcb2b1dad53442f5ba449fcb848b8e76`, from creativecommons.org), notes in `LICENSE-SOURCE.txt` |
| Credit the pack gives | "Salamander Grand Piano V3 by Alexander Holm (https://archive.org/details/SalamanderGrandPianoV3), CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). Changed for music2: …" (README's Credits) |

**What it holds** (641 WAVs, all 48 kHz, 24-bit, stereo; a Yamaha C5, two AKG C414 in AB about 12 cm over the strings):

| Kind | Files | Seconds | Used |
|---|---|---|---|
| Notes: A0 to C8 every minor third (30 notes) × 16 velocity layers, `A0v1.wav` … `C8v16.wav` | 480 | 6595 | 240: layers 1, 2, 4, 6, 9, 12, 14, 16 |
| Key-up (hammer) noise, one per key, `rel1.wav` … `rel88.wav` | 88 | 40 | all 88, as release sounds |
| String resonance releases, 3 layers, every minor third, `harmL*`, `harmS*`, `harmV3*` | 69 | 159 | no: they play with the pedal and by time held |
| Pedal down and up noises, `pedalD1/2`, `pedalU1/2` | 4 | 14 | no: they need the pedal (CC 64) |

**Measured** (`meas/orig-attack.csv`, `meas/orig-rel.csv`, by `tools/analyse.py`):
- The layers span 21 dB of loudness (v1 −32.3, v16 −11.6 LUFS over the first 0.4 s, medians), and
  brightness rises from 565 to 1141 Hz (spectral centroid, first 0.3 s): velocity changes the tone.
  Every v16 was normalised by its author to −1.5 dBFS peak, so the high notes are quieter in loudness.
- Tuning: a concert stretch, A0 −25 cents, A4 +2, A5 +8, C7 +23, A7 +38; C8 is +99 cents (a
  semitone sharp, two strings at 4397 and 4433 Hz). Each layer of a note agrees within 1–3 cents
  (C3's softest −7.9 against −3.5 to −5.5).
- Noise: floor about −80 dBFS; no low cut on export: under 20 Hz some soft recordings (C4v1) hold
  more energy than the note itself, and the high notes carry rumble to 100 Hz.
- Leading silence 0.5–28 ms before the hammer; notes run 3.9 s (C8) to 25 s (A0).
- Noises in the ring, found by `tools/tailcheck.py` (the spectrum with the note's overtones masked
  out, frame against its surroundings) among the kept recordings: low thumps in F#3v16 at 3.1 s,
  C6v14 at 3.4 s and C8v14 at 2.9 s; bursts in C8v9 at 2.5 s, A7v16 at 2.4 s, A5v4 at 4.9 s and
  F#1v1 at 9.4 s; each 30–45 dB under the note's start. (Others lie past the lengths kept: the
  Accurate-Salamander project's notes name C4v9 "struck twice", where this check finds a burst
  14.9 s in, and C4v15's footsteps, a layer not kept.)
  In the pack: the thumps go with the low cut after the strike, the bursts end their recordings
  just before, and F#3 plays layer 15 for 16. After that the check finds nothing past 0.5 s.
- Tone breaks: C3's layers are about a third darker than the notes either side, F#3's a third
  brighter (spectral centroid of the first 0.3 s). Measured overtone by overtone
  (`tools/partials.py`): in every layer C3's 4th overtone is 16–22 dB under its neighbours',
  F#3's fundamental 13–26 dB, A1's fundamental 11–15 dB. The pack restores those three with a
  narrow boost (deficit less 6 dB, at most 12 dB).
- Key-up sounds: 0.456 s each, normalised to about 0 dBFS, mostly mechanical noise (under 2 % of
  their energy at the note's own overtones from C4 up).

## Accurate-Salamander Grand Piano V6.3 (compared, not used)

| | |
|---|---|
| Folder | `/home/jerry/m2-runs/launch/pop/sources/accurate-salamander-v6.3/` (extracted in `x/`) |
| From | https://archive.org/details/httpswww.ir.isas.jaxa.jpcyamauchaccuratesalamander, file `AccurateSalamanderGrandPianoV6.3_48khz24bit_flac.zip` (project page https://www.ir.isas.jaxa.jp/~cyamauch/AccurateSalamander/) |
| Bytes | 790483327 |
| sha256 | `5f22c5ab11820782d76bdc96a235d94648cc7db804b6d9bcd1ba8241d24de3d9` |
| sha1 | `ea655c2d8f5a4ec4ac440d0cc1cf9096b2ca9f8a` (matches archive.org's own) |
| Author | Chisato Yamauchi (Accurate-Salamander Project), remastering Alexander Holm's recordings; retuned by the piano tuner Hiroharu Narikawa |
| Licence | **CC BY 3.0**: its `README.txt`: "Licence: CC-by (same licence as the original version) http://creativecommons.org/licenses/by/3.0/" (archive.org's metadata says 4.0; the author's files say 3.0). Notes in `LICENSE-SOURCE.txt` |

**What it holds:** the same 641 recordings (FLAC, 24-bit), remastered: every layer of every note
evened to one loudness, overtones filtered, spot noises removed, tuned by the rate in each file's
header (47862–48250 Hz). `src/assign.txt` records its fixes: F#1 is A1's recording 3 semitones
down and C3 is A2's 3 semitones up (header rates 40410 and 56950 Hz); F#2's two softest layers,
C4v9 (struck twice) and C4v15 (footsteps) are replaced by neighbours; D#6's layers 10–16 all play
layer 9 ("high-frequency attack noise").

**Why not:** measured on the same 8 layers (`tools/compare.py`, `meas/acc-attack.csv`):
- darker: 5–13 % lower brightness in every layer (491 against 565 Hz at layer 1, 1061 against
  1141 at 16), where this pack wants the C5's bright pop chord;
- D#6 (keys D6–E6) has no loud layer: its layer 9 plays up to the hardest touch;
- C3 and F#1 are pitch-shifted neighbours, not recordings of those strings;
- it keeps the rumble under 20 Hz (median −23 dB against the rest, worst −3 dB) and still has 13
  tone breaks over 300 cents (the original 28; F#3's are still there);
- its own tuning is a concert stretch (−20 to +62 cents), which this pack replaces anyway.
Its fixes that matter here (noises, C4v9) fall past the lengths this pack keeps, or are made here
as above. It stays a good runner-up, under the same licence.
