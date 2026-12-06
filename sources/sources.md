# Sources for the second round's recorded instruments

**In short:** what each missing instrument is made from, where it came from, its licence (quoted at the source),
where it is on disk, and what it holds, measured. Written 2026-12-05 by the sources agent for the two pack builders.
Every chosen source is CC0 or public domain except the University of Iowa files (a "use for any purpose without
restriction" statement, no formal licence: the lead decides). Nothing here was run; every archive sits in its own
folder under `sources/<slug>/` with its extracted files in `sources/<slug>/x/` and a `LICENSE-SOURCE.txt` beside it.

## The choices at a glance

| # | Instrument | Source (folder) | Licence | Notes / layers / takes | Verdict |
|---|---|---|---|---|---|
| 1 | Steel-string acoustic guitar | Meta Steel Guitar (`meta-steel-guitar`) | CC0 | every note E2–C6 on all 6 strings (125 string/note pairs), 3 layers, 1 take (same pitch on 2–5 strings) | **Good.** Best found by far |
| 2 | Nylon (classical) guitar | Meta Nylon Guitar (`meta-nylon-guitar`) | CC0 | every note E2–B5 on all 6 strings (116 pairs), 3 layers (soft = fingers, mid and loud = pick), 1 take | **Good**, but B and high-E strings ~20 cents flat (retune) and the 2 loud layers are picked |
| 3a | Electric bass, fingers | Karoryfer Black And Blue Basses, "darkblack" (`karoryfer-black-and-blue-basses`) | CC0 | every note B0–E4 (5-string), 4 layers × 4 takes, release, staccato, ghost notes | **Good.** A hollow-body bass (warm); see runners-up for a solid-body tone |
| 3b | Electric bass, pick | same, "babyblue" | CC0 | every note B0–D#4, 2 layers (4 and 8 takes) | **Good** |
| 3c | Electric bass, slap | — | — | — | **Nothing found** with a usable licence |
| 4 | Clean electric guitar | FreePats FSBS Electric Guitar Clean #1 (`freepats-fsbs-clean`); same notes direct (DI) in `freepats-fsbs-direct` | CC0 | 19 notes C2–C#6 (every 3–4 semitones), 2 layers × 4 takes, long natural ring | **Fair.** Through an amp + effects rack (stereo); runner-up Emilyguitar (DI, 4 × 3) |
| 5 | Upright jazz bass, plucked | Karoryfer Meatbass, pizzicato (`karoryfer-meatbass`) | CC0 | 14 notes A0–C4 (every 3 semitones), 4 layers × 4 takes | **Good.** Optional soft layer: Sneakybass (same bass, every note, 1 layer × 4) |
| 6 | Ukulele | FreePats Ukulele (`freepats-ukulele`) | CC0 | 13 notes C4–C6 (whole tones), 1 layer, 1 take | **Weak but usable.** Nothing better found |
| 7 | Mandolin | — | — | — | **Nothing found** (searched below) |
| 8 | Banjo | ganjo (`ganjo`) | CC0 | 27 notes D#2–B4 (gaps), 1 layer, 1–11 takes | **Fair.** A 6-string guitar-banjo, ~35 cents sharp (retune) |
| 9 | 12-string guitar | — (build from Meta Steel Guitar) | CC0 | — | **No recording found.** Suggest doubling the Meta steel guitar (below) |
| 10 | Celesta | Neil Bickford, A Sampled Celesta (`a-sampled-celesta`) | CC0 | every note C4–C8 except F5, 1 layer, some notes 2–3 takes (raw files) | **Fair–good.** One dynamic layer |
| 11 | Music box | — | — | — | **Nothing downloadable** (one CC-BY Freesound pack needs a login) |
| 12 | Steel pan | Jeff Learman, jSteelDrum v2 (`jlearman-steeldrum`) | Unlicense (public domain) | every note C4–B5, 5 layers, 2–4 takes per zone | **Good** (16-bit; add short fade-outs) |
| 13 | Sitar | Dr. Narayan Bhagawan Raikar, via the Discord SFZ GM Bank (`discord-sfz-gm-bank`) | CC0 | 26 notes C2–G5, white keys only, 1 layer, 1 take | **Weak but usable** |
| 14 | Koto / guzheng | — | — | — | **Nothing found** (the one koto library forbids redistribution) |
| + | Crotales | University of Iowa MIS (`uiowa-crotales`) | "without restriction" statement | every note C6–C8, 2 layers (pp, ff) | **Fair.** Lead decides on the Iowa terms |
| + | Marimba (better than VCSL's?) | University of Iowa MIS, yarn mallets (`uiowa-marimba-yarn-{pp,mf,ff}`) | "without restriction" statement | every note C2–C7, 3 layers, 1 take; files are scales to cut | **Better coverage** than VCSL (10 notes); not more layers or takes |
| + | Vibraphone | University of Iowa MIS, sustain (`uiowa-vibraphone-sustain-{pp,mf,ff}`) | as above | every note C3–F6, 3 layers, 1 take; scales to cut | **Not clearly better** than VCSL's (12 notes × 4 layers). Keep VCSL |

How the numbers were measured: `research/meas.py` (per file: rate, bit depth, channels, peak, the quietest 50 ms
RMS as the noise floor, onset, the first sample's level against the peak, DC, and tuning against the named note
from an FFT peak, with the sounding octave checked), `research/scales.py` (cuts Iowa scale files into notes, then
the same), `research/timbre.py` (brightness = spectral centroid of the first 300 ms; ring = seconds to fall 40 dB),
`research/sf2read.py` (reads a SoundFont's samples), `research/sfzparse.py`. One CSV per library is in
`research/meas/` (columns `first_db`, `cents`, `sub_db` = sounding octave against the file name, and so on).
Run them with `/home/jerry/m2-runs/instruments/world/venv/bin/python -I`.

**File names an octave off.** In Black And Blue Basses, Growlybass, Swagbass, Sneakybass and ganjo, a file named
`b1` sounds B0: the names are one octave above scientific pitch (C4 = middle C = MIDI 60). Their own SFZ files map
them right. Meta, FreePats, Meatbass, Fashionbass, D. Smolken and Iowa names are scientific pitch.

---

## 1. Steel-string acoustic guitar: Meta Steel Guitar

- **From:** Meta Open Sound, https://github.com/facebookincubator/Meta-open-sound (collection
  `systems/instruments/meta-steel-guitar`), release `meta-steel-guitar-v1.0.0` (2026-10-01).
- **Licence:** CC0 1.0. Repository README: "The instruments are public domain under CC0 1.0 Universal (LICENSE):
  use them commercially, change them, and redistribute them, and you don't need to credit anyone." Full text:
  `sources/meta-steel-guitar/x/LICENSE`. Notes: `LICENSE-SOURCE.txt`.
- **On disk:** `sources/meta-steel-guitar/x/` (375 WAVs, the maker's `meta-steel-guitar.sfz`, `SHA256SUMS`: all
  377 entries check OK). The maker's playing guide is `sources/meta-steel-guitar/SPEC-meta-steel-guitar.md` (string
  choice per pitch, velocity splits, fades, 6-voice limit, strum offsets): read it.
- **Holds:** `INSGuitarSteel_String{LowE,A,D,G,B,HighE}_Vel{01,02,03}_{Note}_01.wav`; every fret 0–20 of every
  string (Low E lacks B2), E2–C6 (MIDI 40–84); 3 layers (soft, medium, hard), one take each, but most pitches
  exist on 2–5 strings, which can stand in for takes. 48 kHz, 24-bit (all 24 bits used), stereo.
- **Measured:** peak median −13.6 / −12.7 / −7.4 dBFS for layers 1/2/3 on Low E (the spec: −17.7/−16.4/−10.4 over
  all); brightness 812 → 1166 → 2087 Hz from soft to hard, so velocity changes the tone. Noise floor median
  −89.5 dBFS (74 dB below the peaks). Starts tight (onset median 1.1 ms); 18 files start above −30 dB of their
  peak (e.g. `StringA_Vel01_F4`, `StringA_Vel03_D3`, `StringB_Vel02_Ds4`): give them a 1–2 ms fade-in. One file
  touches full scale. Tuning: median 4.1 cents off, 90 % within 10.6, 4 files beyond 25 (Low E G#2 at all three
  layers, +26 to +34, and Low E F#3 loud, −27): retune per sample from the CSV. Ring 3–4.5 s to −40 dB; files run 1.9–18.5 s, so plenty of natural decay.
- **Runners-up:** Discord SFZ GM Bank's Martin HD-28 by Jeff Learman (CC0; 15 notes, one layer, 16-bit 44.1 kHz
  mono, short and noisy: noise 33 dB below peak); FreePats FSS Steel-String (GPL-3.0 with an exception, not CC0
  or CC-BY; a subset of FlameStudios' Seagull); Malaclypse's Ella Gitauru in "Blue Jeans and Moonbeams" (MIT, but
  16 kHz mono Ogg Vorbis: too low quality; downloaded to `bjam-ella-gitauru`, not to use).

## 2. Nylon-string guitar: Meta Nylon Guitar

- **From:** Meta Open Sound, collection `systems/instruments/meta-nylon-guitar`, release
  `meta-nylon-guitar-v1.0.0` (2026-10-01).
- **Licence:** CC0 1.0, as above. Full text `sources/meta-nylon-guitar/x/LICENSE`.
- **On disk:** `sources/meta-nylon-guitar/x/` (348 WAVs, SFZ, `SHA256SUMS` checks OK). Guide:
  `SPEC-meta-nylon-guitar.md`.
- **Holds:** `INSGuitarNylon_String{…}_Vel{01Finger,02Pick,03Pick}_{Note}_01.wav`; frets 0–19 on all 6 strings,
  E2–B5 (MIDI 40–83); 3 layers: soft played with the fingers, medium and loud with a pick; one take each. 48 kHz,
  24-bit, stereo.
- **Measured:** brightness 549 → 988 → 1989 Hz (finger → light pick → firm pick). Noise floor median −91.8 dBFS.
  29 files start above −30 dB of peak (fade-in 1–2 ms). **Tuning is the weak spot:** the B and high-E strings are
  about 20 cents flat on every note (means −19.6 and −19.6 cents), the other strings near 0 with ±9 cents spread;
  median 9.3 cents, 32 files beyond 25 cents. Retune every sample (the CSV has each one).
- **Choice to know about:** a classical guitar is normally played with the fingers; here the two louder layers are
  picked, which sounds brighter, with a pick click. Played by itself it should still read as a nylon guitar; if the
  lead's ears say the pick layers sound wrong, the runner-up below is fingers at all three dynamics.
- **Runners-up:**
  - **University of Iowa MIS guitar** (`uiowa-guitar`): a Raimundo 118 classical guitar played by Brian Penkrot,
    2011, anechoic chamber, 24-bit 96 kHz stereo; every note on every string (E2–B5), pp, mf and ff, all fingered.
    But: each file is a chromatic scale on one string and has to be cut into notes (39 of the 45 files have digital
    silence between notes and cut cleanly with `scales.py`; the other 6 have no clean gaps and need hand-checking); the whole guitar is 15–40 cents flat with
    ±10 cents spread; strong rumble below 20 Hz (high-pass at 40 Hz); licence is a statement, not CC0 (see §+).
    1.2 GB zip.
  - FreePats Spanish Classical Guitar (CC0, `freepats-spanish-classical-guitar`): 48 notes G1–C6, one layer, 16-bit
    44.1 kHz mono, normalised to 0 dBFS, recorded 2008 "in far from ideal" conditions and filtered. Clearly worse.
  - quartertone's ClassicalGuitar-multisampled on Freesound (CC-BY; Yamaha Eterna, 5 layers): Freesound needs an
    account to download; not tried.

## 3. Electric bass: Karoryfer Black And Blue Basses

- **From:** https://github.com/sfzinstruments/karoryfer.black-and-blue-basses, release v1.002; page
  https://karoryfer-samples.myshopify.com/pages/free-black-and-blue-basses ("Open source, released under CC-0
  license.").
- **Licence:** CC0 1.0. Karoryfer's free page: "All our free sample libraries are under a Creative Commons Zero
  license. Older downloads may include a less permissive license, but we changed that and now they are all CC0."
  Full text `sources/karoryfer-black-and-blue-basses/x/license`.
- **On disk:** `sources/karoryfer-black-and-blue-basses/x/` (`Samples/`, `Programs/*.sfz`, the user guide PDF).
- **What it is:** two 5-string basses tuned BEADG, recorded direct (no amp). **darkblack** = a Washburn AB-95
  hollow-body played with the fingers, neck pickup. **babyblue** = a Thunderbird-shaped parts bass played with a
  pick, bridge pickup. 44.1 kHz, 24-bit, mono.
- **Holds (sounding pitch):**
  - darkblack plucks `Samples/darkblack/reg/darkblack_{note}_{p,mp,mf,f}_rr{1-4}.wav`: every note B0–E4 (42),
    4 layers × 4 takes = 672. Releases `rel/` (4 takes), staccato `stac/` (4 takes), ghost notes `ghost/`
    (p, f × 4), behind-the-bridge `btb/`.
  - babyblue `Samples/babyblue/reg/babyblue_{note}_{f,ff}_rr{n}.wav`: every note B0–D#4 (41), f × 4 takes and
    ff × 8 takes = 492. `fake_det`, `fake_ntp`: extra low notes down to E0 (the guide: "samples going down to E, an
    octave below a standard low E, in two versions"), optional.
- **Measured:** darkblack peak median −17.9/−13.2/−7.7/−2.9 dBFS (p/mp/mf/f), brightness 299/287/412/708 Hz:
  the tone opens up with velocity. No clipped files. Noise floor median −72 dBFS (64.6 dB below peak: the hum of a
  direct-recorded bass; fine under a mix, audible soloed at the end of a long note, so fade the tails). Plucks
  ring ~4.8 s; files 5 s. Onset ~10 ms of silence before every note (trim or offset). 32 babyblue files start
  above −30 dB of peak (pick attacks cut tight: 1 ms fade-in). Tuning (plucks): median 6.3 cents (darkblack),
  8.3 (babyblue), 90 % within 17–18; staccato and ghost notes are too short to tune.
- **Slap:** none here, and nothing else found: Project16 Rickenbacker 4001 has slap but is CC BY-NC-SA (no); Luke
  Brinkley's free Slap Bass states no licence; NeoSoundFonts' "SP-BMS-Slap-Pull" is CC0 but a phone recording.
- **Runners-up (all CC0, all direct, all downloaded and measured):**
  - Growlybass (`karoryfer-growlybass`): Squier Jazz Bass, standard tuning, played hard (rock/punk), 4 layers × 4
    takes, but only every 3 semitones (C#1–D#4); **34 of its 48 loudest files are clipped**.
  - Fashionbass (`karoryfer-fashionbass`): solid-body, neck pickup, roundwounds, 5 layers × 3 takes, every 3
    semitones (F#0–A4), 32-bit float; fifths tuning. A more usual solid-body sound if the hollow-body is too warm.
  - Swagbass (`karoryfer-swagbass`): flatwounds, neck pickup, 3 layers × 4 takes, every 3 semitones (A0–A4).
  - FreePats Bass YR finger/pick (`freepats-bass-yr-*`): one octave E1–D#2 stretched, one layer, noisy (46 dB).
  - Pastabass (a Bass VI) and Big Little Bass: not standard basses; not downloaded.

## 4. Clean electric guitar: FreePats FSBS Clean #1

- **From:** https://freepats.zenvoid.org/ElectricGuitar/clean-electric-guitar.html, release 2026-08-07
  (`EGuitarFSBS-clean-SFZ+FLAC-20260807.7z`), and the same notes unprocessed, release 2022-09-11
  (`EGuitarFSBS-direct-SFZ+FLAC-20220911.7z`).
- **Licence:** CC0. Page: "Published under the terms of the Creative Commons CC0 1.0 public domain dedication."
  Full text `x/EGuitarFSBS-clean SFZ+FLAC-20260807/LICENSE.txt`.
- **Amp or direct:** recorded **direct** from a basic Fender electric (bridge pickup); the "clean" set is that DI
  "processed through an amplifier and effects rack to create a clean guitar sound" (README). It is stereo (left-right
  correlation 0.63): a stereo effect, maybe chorus or reverb, is baked in. The "direct" set (`freepats-fsbs-direct`)
  is the raw DI, mono, the same performances.
- **Holds:** `samples/bridge/{Note}_s{string}_{,soft_}{take}.flac`: 19 notes C2–C#6 across the 6 strings (every 3–4
  semitones; the middle strings are thin), 2 layers (normal, soft) × 4 takes (a few have fewer). 48 kHz, 24-bit.
- **Measured:** every file normalised to 0 dBFS (set the layer levels yourself); 10 of 80 checked touch full scale.
  Tuning excellent (median 1.9 cents, 90 % within 4.8). Very long natural ring (median file 15.8 s, up to 42 s).
  Soft layer is much darker (brightness 367 Hz against 1641 Hz): a different touch, so the velocity change is big.
  Noise floor −107 dBFS (direct).
- **Why this one:** music2 has no clean amp yet (only `@m2/effects`' drive), and a guitar recorded direct sounds
  thin and plinky without one. FSBS Clean already went through an amp. If the lead prefers a dry DI source plus a
  future amp, take the runner-up.
- **Runners-up:** Karoryfer Emilyguitar (`karoryfer-emilyguitar`, CC0): an Epiphone SG-style guitar with flatwound
  strings, recorded **direct**, both pickups; 18 notes C#2–D6 every 3 semitones, **4 layers × 3 takes**, release
  and noise samples; tuning median 3.0 cents; noise −76 dBFS; files cut at 4.22 s; 7 of 15 loudest files clipped.
  More playable, but dark (flatwounds) and needs an amp. Shinyguitar (archtop, overlaps the hollow-body pack) and
  FSBS Clean #2 "Jazz" (same overlap): not taken.

## 5. Upright jazz bass, plucked: Karoryfer Meatbass

- **From:** https://github.com/sfzinstruments/karoryfer.meatbass, release v1.001; page
  https://karoryfer-samples.myshopify.com/pages/free-meatbass ("this double bass is more folk/pop than classical").
- **Licence:** CC0 1.0 (Karoryfer's free page, as in §3). Full text `x/Meatbass/LICENSE`.
- **What it is:** a 1958 Otto Rubner double bass, Thomastik Spirocore strings (the jazz standard), fifths tuning
  CGDA, played and mapped by D. Smolken, recorded by Ludwik Zamenhof.
- **Holds:** `Samples/pizz/{note}_vl{1-4}_rr{1-4}.wav`: 14 notes A0–C4 every 3 semitones, **4 layers × 4 takes**
  (224); also arco (not needed). 44.1 kHz, 24-bit, mono.
- **Measured:** peak median −12.8/−8.2/−4.2/−3.2 dBFS; brightness 224 → 486 Hz with velocity; ring 2–3.3 s; noise
  floor −82 dBFS (76 dB below peak). Tuning median 9.9 cents (90 % within 20.7; a fretless instrument, retune).
  6 of the 10 loudest files clip briefly.
- **Optional soft layer:** Sneakybass (`karoryfer-sneakybass`, CC0, same bass and player, "pizzicato at sneaky late
  night practice volume"): every note C1–C4 (names say C2–C5), 1 dynamic × 4 takes, stereo, plus ghost notes,
  mutes, fingering and release noises. Warm and quiet; a different recording, so blend with care.
- **Runners-up:** D. Smolken's double bass (`dsmolken-double-bass`, CC0, same bass, 2013): 11 notes, 3 layers ×
  ~4 takes, very clean (noise −102 dBFS), sparser. pjcohen's "Standup Upright Acoustic Double Bass" on Freesound
  (CC0, 133 sounds incl. Bartók pizz): needs a Freesound account. University of Iowa double bass: classical.

## 6. Ukulele: FreePats Ukulele

- **From:** https://freepats.zenvoid.org/GuitarFamily/ukulele.html, release 2026-08-11 (Mateusz Dąbrowski, a
  Flight Fireball tenor ukulele, RØDE Podcaster mic).
- **Licence:** CC0 ("Published under the terms of the Creative Commons CC0 1.0 public domain dedication.").
  Full text `x/Ukulele SFZ+FLAC-20260811/LICENSE.txt`.
- **Holds:** 13 notes C4–C6 (mostly whole tones), one layer, one take; a body tap and a chuck (the chuck file
  uses a 7z filter neither py7zr nor bsdtar reads, so it is missing; the 13 notes and the tap extracted fine).
  48 kHz, 24-bit, mono.
- **Measured:** peak median −5 dBFS; tuning median 3.8 cents; noise −73 dBFS; 1.1–3.3 s long.
- **Verdict:** usable, thin (one layer, notes 2 semitones apart). Nothing better found: thgrund/samples-ukulele
  (CC0) has only C3 and C4; NeoSoundFonts' Simone Piervergili ukulele (CC0) is a 1.3 MB phone recording.

## 7. Mandolin: nothing good enough

Searched: sfzinstruments (Terkelsen's Mandolin: no licence at all, a GigaSampler conversion), the G-Town Church
Sampling Project mandolin (14 samples, **CC Sampling Plus 1.0**: not allowed), Philharmonia (excluded),
FreePats, VCSL/VSCO, Karoryfer, GitHub code search, NeoSoundFonts' CC0 list (lists "Mandolin: X", none),
Freesound: Department64 "Mandolin Tones" (CC-BY, 16 sounds, sparse; needs an account). Nothing with a clear
licence and enough notes.

## 8. Banjo: ganjo

- **From:** https://github.com/sfzinstruments/ganjo, release v1.000 (an SX 6-string banjo, "guitar banjo",
  recorded and mapped by itsclipping).
- **Licence:** CC0 1.0, `x/ganjo/LICENSE.md` (the CC0 legal code).
- **Holds:** `Common/Banjo_Common - {Note}[_{take}].wav`, 27 notes D#2–B4 sounding (names say D#3–B5), missing
  C3, D4, E4, F4, F#4 and A4 (sounding), one layer, 1–11 takes (A#3 has 11). 44.1 kHz, 32-bit float, stereo,
  each normalised to 0 dBFS; short (median 1.2 s).
- **Measured:** the whole instrument is about **35 cents sharp** (mean +34, spread 15): retune per sample. Clean
  floor (−98 dBFS).
- **Verdict:** fair: a banjo sound on a guitar's neck, so no short fifth-string drone.
- **Runner-up:** FlameStudios Kay 5-String Banjo (https://github.com/sfzinstruments/FlameStudios.Kay5StringBanjo):
  a real 5-string, 978 samples, but `LICENSE.txt` is **GPL-3.0-or-later** ("This sample is released under the GNU
  GPL license") with no exception for redistributors, and its readme notes clipping and noise in the originals. Not
  CC0 or CC-BY: lead decides; not downloaded.

## 9. 12-string guitar: no recording found

No 12-string recording with a clear licence: the Ovation Guitar on sfzinstruments has no licence; Ella Gitauru
(MIT) makes its 12-string by doubling its 6-string samples, at 16 kHz. Suggestion for the builder: build it from
the Meta Steel Guitar as a real 12-string is strung: for the E, A, D and G courses, add the same note an octave up
(take it from a higher string, so it isn't the same recording), about 12 dB quieter, 5–15 ms later and +3–5 cents;
for the B and high-E courses add a unison from another string a few cents off. Then it plays from one source.

## 10. Celesta: A Sampled Celesta (Neil Bickford)

- **From:** https://gitlab.com/echoparallax/a-sampled-celesta (formerly gitlab.com/Nbickford/a-sampled-celesta),
  commit 934c7fd6 (2020-12-06). The README's Google Drive links (ready sample packs) are dead (404); the repository
  archive includes everything needed.
- **Licence:** audio CC0 1.0, code MIT. `LICENSE`: "audio files and presets (.sfz, .sf2, .wav, and .RfxChain
  files) are distributed under the CC0 1.0 Universal license."
- **On disk:** `sources/a-sampled-celesta/x/a-sampled-celesta-934c7fd6…/`:
  - `Samples/Celesta Tuned Denoised Mix.sf2`: the finished set (tuned, denoised, both mic pairs mixed): 48 notes
    C4–C8 (F5 left out: that key chimes on the real instrument; the maker fills it from E5/F#5), plus creak, key
    release, pedal down and pedal up. 48 kHz, **16-bit**, stereo. `research/sf2read.py` writes them out as WAVs
    (I put a copy in `research/work/celesta-sf2/`, 104 mono files, L and R).
  - `Celeste Samples Source - H4n Pro.wav` (X/Y pair) and `… - BlueL - StirlingR.wav` (spaced pair): the raw
    recordings, 24-bit 48 kHz stereo, 10.7 minutes each; `Sample Separation.rpp` (REAPER project) marks every note
    by name and take: all 49 keys once, 15 of them twice, 4 three times (plus pedal, key and creak noises). Cutting
    these gives 24-bit notes and the extra takes.
- **What it is:** a Mustel celesta (C4–C8), close-miked from the back, one dynamic layer.
- **Measured (SF2):** peaks all −1.9 dBFS (normalised); noise floor −94.6 dBFS; 3.5–11 s long; tuning a steady
  **+9 cents** on most notes (retune all by −9). Velocity can only be level plus a filter: one layer.
- **Runners-up:** pjcohen "Celesta" on Freesound (CC-BY 4.0, 49 notes; needs an account); Macsat-Rd "Celesta"
  (CC0, 12 field recordings; needs an account). Sonatina (Sampling Plus), VPO, Muse Sounds: excluded.

## 11. Music box: nothing downloadable

Searched: FreePats, sfzinstruments, VCSL, GitHub, OpenGameArt (only CC0 music tracks, not notes), NeoSoundFonts
("Music Box: FreeSound"), Freesound. Best found: UbikPhonik "Music Box Samples" on Freesound (CC-BY, 15 notes of a
crank music box's two-octave A-flat major scale, 24-bit 48 kHz): diatonic only, and Freesound needs an account to
download. TwinkleStar, Toystoystoys, Pianobook "Simple Musicbox": licences not open.

## 12. Steel pan: jSteelDrum (Jeff Learman)

- **From:** https://github.com/sfzinstruments/jlearman.SteelDrum, commit dc15a36 (version 2, recorded 2021; a
  hand-made Trinidad tenor pan, mid-side stereo: AT4033a + Studio Projects B3).
- **Licence:** The Unlicense (public domain): "This is free and unencumbered software released into the public
  domain. Anyone is free to copy, modify, publish, use, compile, sell, or distribute …". Full text
  `x/jlearman.SteelDrum-dc15a36…/LICENSE`.
- **Holds:** `flac/SteelDrum_*.flac` and `jsdb_*.flac` (368): every note C4–B5 (24), 5 layers (files `_1`, `_2`,
  `_3`, `_3a`, `_4`, crossfaded in `jSteelDrum.sfz`), 2–4 takes per note and layer. 44.1 kHz, **16-bit**, stereo
  (mid-side; the SFZ's CC1 sets the width).
- **Measured:** brightness 853 → 2081 Hz from layer 1 to 4; peaks normalised (layers 2–4 at 0 dBFS, one file at
  full scale); noise floor −70 dBFS, and **files end at that noise without a fade** (add 30–100 ms fade-outs);
  ring ~0.9 s to −40 dB, files 1.1–4.3 s. Tuning median 8.7 cents (a pan's tuning; retune).
- **Runners-up:** Kastendieck Steel Drum (sfzinstruments; 3 layers; no licence, and the person who repacked it
  says "I have no idea what license this is under"); paniPuri/urbanPan (no licence on the recordings).

## 13. Sitar: Discord SFZ GM Bank (Dr. Narayan Bhagawan Raikar)

- **From:** https://github.com/sfzinstruments/Discord-SFZ-GM-Bank, commit 7a9c478, folder
  `Discord GM/Melodic/105-Sitar/`.
- **Licence:** CC0, contributed to this bank by the recordist. `Sitar.sfz`: "// License: CC0, Dr. Narayan Bhagawan
  Raikar"; `readme.md`: "Sitar samples and SFZ contributed by Dr. Narayan Bhagawan Raikar with CC0 license. Will need
  testing for quality etc." The bank's README: "Only CC0, CC-BY, and equivalent licences are allowed."
- **Holds:** `Str01.flac`–`Str26.flac`: 26 notes C2–G5, **white keys only** (black keys play the note below,
  pitched up), one layer, one take; `Ssld01–19.flac`: slides (legato). 44.1 kHz, 16-bit, stereo, ~6 s.
- **Measured:** peak median −5.3 dBFS; noise floor −62 dBFS and **the files end at the noise** (fade them);
  tuning median 7.2 cents (90 % within 14).
- **Verdict:** weak but the only CC0 sitar found. Nothing else: SampleScience's Sitar Renaissance and others are
  freeware without redistribution.

## 14. Koto / guzheng: nothing found

- Unreal Instruments "13Strings KOTO" (C3–C6, 2 takes, 48 kHz FLAC) looked good, so I downloaded it to read its
  terms: "ライブラリを許可無く加工、二次配布する事を禁止します" ("modifying or redistributing the library without
  permission is prohibited"). **Excluded and deleted**; `sources/unreal-koto/EXCLUDED.txt` keeps the record.
- Also searched: sfzinstruments, GitHub code search, Freesound (koto loops and improvisations only; one CC0 guzheng
  recording by Pufermufin, sliced elsewhere, not a multisample), TW!NGTWANG on itch.io (56 tiny samples, licence
  not open). The closest thing we already have is VCSL's Dan Tranh (CC0), a Vietnamese zither of the same family.

## + Crotales: University of Iowa MIS

- **From:** https://theremin.music.uiowa.edu/MIScrotales.html (Andrew Thierauf, 2013, anechoic chamber, three
  Earthworks QTC40 in a Decca tree).
- **Licence (all Iowa files):** no formal licence. MIS page: "Since 1997, these recordings have been freely
  available on this website and may be downloaded and used for any projects, without restrictions." Staff page:
  "These recordings may be freely used for any purpose without restriction". In my reading that allows putting them
  in a pack (Karoryfer's CC0 Scarypiano is built on Iowa piano samples), but it is not CC0 or CC-BY by name, so
  **the lead decides**.
- **Holds:** `x/crotale.{Note}.{pp,ff}.aif`: every note C6–C8 (25) at pp and ff (50 files, downloaded one by one;
  `MANIFEST.tsv` has each URL and sha256). 44.1 kHz, 24-bit, stereo (2 files mono).
- **Measured:** ff peak median −5.1 dBFS, pp only −46.5 (so pp sits 30 dB above the −77 dBFS noise: raise it
  carefully); onset after ~22 ms of silence; tuning a steady +18 cents (retune).

## + Marimba and vibraphone: University of Iowa MIS (optional)

- What we have now (VCSL): marimba 10 notes (F1 … C6, 4–7 semitones apart) × 3 layers; vibraphone 12 notes × 4
  layers (two mallet hardnesses).
- **Marimba, yarn mallets** (`uiowa-marimba-yarn-{pp,mf,ff}`, 2013, 24-bit 44.1 kHz stereo, anechoic): every note
  C2–C7 (61) at pp, mf and ff, one take; files are octave scales (`Marimba.yarn.ff.C3B3.aif`) to cut into notes
  (`scales.py` does it; the pp files need care, they are quiet). mf/ff tuning a steady +14 cents; noise −87 dBFS.
  **Clearly better note coverage than VCSL; not more layers, no takes.** Lead decides (and on the Iowa terms).
- **Vibraphone, sustain** (`uiowa-vibraphone-sustain-{pp,mf,ff}`, 2013): every note C3–F6, 3 layers, long rings
  (~20 s); the pp layer peaks around −65 dBFS, and my quick cutter mis-splits these files. Not clearly better than
  VCSL's: **keep VCSL**.

## Last resort looked at: General MIDI SoundFonts (quality too low; recommend not using)

For the empty slots (mandolin, music box, koto, slap bass, 12-string) the brief allowed a GM SoundFont as a last
resort. Both were checked; neither is worth shipping.

- **FluidR3 GM** (`sources/fluidr3-gm/FluidR3_GM.sf2`, from https://github.com/jlearman/fluid-soundfont release
  v3.2, a copy of Ubuntu's `fluid-soundfont` package). Licence MIT: README "Copyright (c) 2000-2002, 2008 Frank Wen
  … I hereby release Fluid under the MIT license, as described in COPYING", and "Fluid was constructed in part from
  samples found in the public domain that I edited/cleaned/remixed/programmed and largely from recordings of my own"
  (README and COPYING saved beside the file). MIT asks for the notice in a redistribution, like CC-BY. **Measured:**
  music box 11 notes G#3–G8 (4–13 semitones apart), slap bass 9 notes at 22 kHz (5–15 semitones apart, tuning
  ±57 cents), koto 3 notes. The music box and koto samples are 0.2–0.9 s fragments with 5–70 ms loops; the slap bass is 22 kHz
  with short loops. Not a realistic instrument; no mandolin or 12-string at all.
- **GeneralUser GS** (https://github.com/mrbumpy409/GeneralUser-GS, v2.0.3): its own licence says "I cannot be 100%
  sure where all of the samples originated … many 'free' SoundFonts available on the web may indeed contain samples
  of questionable origin." Unclear provenance: excluded, not downloaded.

---

## Downloads (every archive, its URL and sha256)

My downloads total 7.1 GB of archives (about 15 GB extracted, with other agents' folders also in `sources/`).
The same table is `research/downloads.tsv`.

| Folder | File | Bytes | sha256 | URL |
|---|---|---|---|---|
| meta-steel-guitar | meta-open-sound-meta-steel-guitar-wav.zip | 663385210 | caaa8a9c07217f4a82d1dfd9f5657c286155464b66bf4dd27797811c2558a909 | https://github.com/facebookincubator/Meta-open-sound/releases/download/meta-steel-guitar-v1.0.0/meta-open-sound-meta-steel-guitar-wav.zip |
| meta-nylon-guitar | meta-open-sound-meta-nylon-guitar-wav.zip | 423127309 | e7fa168b97a72ecc1257917f85cb524fe7c2e1f098dfdcaf8f5c0e29cabe768e | https://github.com/facebookincubator/Meta-open-sound/releases/download/meta-nylon-guitar-v1.0.0/meta-open-sound-meta-nylon-guitar-wav.zip |
| karoryfer-black-and-blue-basses | Black_And_Blue_Basses_1002.zip | 1008690586 | cf77fc782abf996826fe75cfd948d356968de7c8b967c471c6a433835d2b4f55 | https://github.com/sfzinstruments/karoryfer.black-and-blue-basses/releases/download/v1.002/Black_And_Blue_Basses_1002.zip |
| freepats-fsbs-clean | EGuitarFSBS-clean-SFZ+FLAC-20260807.7z | 123736791 | a929a3cbfc8289e325be56dab49f5fd560bbc3995c40b69f8f05caee380e8be3 | https://github.com/freepats/electric-guitar-FSBS-clean/releases/download/2026-08-07/EGuitarFSBS-clean-SFZ+FLAC-20260807.7z |
| freepats-fsbs-direct | EGuitarFSBS-direct-SFZ+FLAC-20220911.7z | 77076723 | 7ab2a4551bb8847342d6fd10cc56e0642fcaf43f3be8d665269c4dc9bfbbd599 | https://github.com/freepats/electric-guitar-FSBS-direct/releases/download/2022-09-11/EGuitarFSBS-direct-SFZ+FLAC-20220911.7z |
| karoryfer-meatbass | Karoryfer.Meatbass.v1.001.zip | 255425351 | bc053061d4f39fb76ba56bc1f323efa228d1f63757c331738812479bcf04fe96 | https://github.com/sfzinstruments/karoryfer.meatbass/releases/download/v1.001/Karoryfer.Meatbass.v1.001.zip |
| karoryfer-sneakybass | Sneakybass_v1.000.zip | 340462855 | df57ef935f2d006d83f898f615893cd2e9f93d00d01fb03921c54cd6dd5014dd | https://github.com/sfzinstruments/karoryfer.sneakybass/releases/download/v1.000/Sneakybass_v1.000.zip |
| freepats-ukulele | Ukulele-SFZ+FLAC-20260811.7z | 2402413 | d71b66382687175dca8aad53cad3290f6b418d48b6a2c0722af58b372f054bf4 | https://github.com/freepats/ukulele1/releases/download/2026-08-11/Ukulele-SFZ+FLAC-20260811.7z |
| ganjo | ganjo-v1.000.zip | 24314117 | 94f3e91cf74abab0b72e034ebf88e447af3682ae1c308625eb40f0b7b11488a1 | https://github.com/sfzinstruments/ganjo/releases/download/v1.000/ganjo-v1.000.zip |
| a-sampled-celesta | a-sampled-celesta-934c7fd6.zip | 343768648 | 5a3c3e220b53840e98ef88a59833f6add50fabf478803b9a7e48f36535c60330 | https://gitlab.com/echoparallax/a-sampled-celesta/-/archive/934c7fd6ab414668dcb7acf391745337bc6c426a/a-sampled-celesta-934c7fd6.zip |
| jlearman-steeldrum | jlearman.SteelDrum-dc15a36.zip | 39763772 | ae65eeba3971ef910ac138c0221cef3f86a4de7578eedeb381f05e1050e085f6 | https://codeload.github.com/sfzinstruments/jlearman.SteelDrum/zip/dc15a36ad69a43b0d240fcbd0cc78fbc61b2b47e |
| discord-sfz-gm-bank | Discord-SFZ-GM-Bank-7a9c478.zip | 183694196 | 7f298c8275ab67ec0e2021a5a1c0d50c376a5d011729ac46d3dd46f632d478dd | https://codeload.github.com/sfzinstruments/Discord-SFZ-GM-Bank/zip/7a9c478fe331f94f246d33332f0adedb25bbbe27 |
| uiowa-crotales | 50 AIFF files (MANIFEST.tsv) | 123679765 | manifest bbc888396b3aeb462b2bcc2eb572680ff8facd92433f8e2b76362a39c36bba56 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/crotales/crotale.{Note}.{pp,ff}.aif |
| uiowa-marimba-yarn-pp | Marimba.yarn.pp.zip | 46790440 | 525a8e8d8d9f7d2c0e10a24bca5527b7db3a5cfc2e44272f264f9c150b2f4ff2 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Marimba/Marimba.yarn.pp.zip |
| uiowa-marimba-yarn-mf | Marimba.yarn.mf.zip | 48988473 | c56bfad554b48343b79a98d95c8998b74db2145095dca7b726ee467207dc3b5c | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Marimba/Marimba.yarn.mf.zip |
| uiowa-marimba-yarn-ff | Marimba.yarn.ff.zip | 67677140 | 04421274dd4c6015376d5136b09a98ebb4241b9ef6d445faee211250b5902449 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Marimba/Marimba.yarn.ff.zip |
| uiowa-vibraphone-sustain-pp | Vibraphone.sustain.pp.zip | 123803805 | dcb58fdf41f3f0b2e9124380dab73e248de6720a2dbf7278e7af99e9de0c0dd7 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Vibraphone/Vibraphone.sustain.pp.zip |
| uiowa-vibraphone-sustain-mf | Vibraphone.sustain.mf.zip | 192952235 | e8c06418f645bedcfb4681ce50a99ed38d9b76062b5f528d1b6825e62d66d855 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Vibraphone/Vibraphone.sustain.mf.zip |
| uiowa-vibraphone-sustain-ff | Vibraphone.sustain.ff.zip | 216716701 | 629bcc88c82133cf66aa7e0f79f8dc822486a52811a7b8c46dd2d535f8655fa0 | https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Vibraphone/Vibraphone.sustain.ff.zip |
| uiowa-guitar (runner-up) | Guitar.stereo.2496.zip | 1221526849 | dbf3b363cb212f0303920aa9388e5769bd7914b3fe53fbfa808178ef5e2aae12 | https://theremin.music.uiowa.edu/sound%20files/MIS/Piano_Other/guitar/Guitar.stereo.2496.zip |
| karoryfer-emilyguitar (runner-up) | Karoryfer.Emilyguitar.v1.001.zip | 103484350 | ffef3b28972763820bee73660a25cf47ea6e13b184342fd5d325a5631598cacb | https://github.com/sfzinstruments/karoryfer.emilyguitar/releases/download/v1.001/Karoryfer.Emilyguitar.v1.001.zip |
| karoryfer-growlybass (runner-up) | Karoryfer.Growlybass.v1.002.zip | 167454256 | b92dca75494fa39d6e8d8b8addaabfe70c5aaa59b5f9a0f624be6de51a2374bc | https://github.com/sfzinstruments/karoryfer.growlybass/releases/download/v1.002/Karoryfer.Growlybass.v1.002.zip |
| karoryfer-fashionbass (runner-up) | Karoryfer.Fashionbass.v1.001.zip | 316328061 | 3beaa956b8ff97d9f0e7f31d263453fe113a2d07d4be99146b3590c8f5dd5442 | https://github.com/sfzinstruments/karoryfer.fashionbass/releases/download/v1.001/Karoryfer.Fashionbass.v1.001.zip |
| karoryfer-swagbass (runner-up) | Karoryfer.Swagbass.v1.001.zip | 144579232 | 4b4db964413be99a597da246651961e1c4dbb0004db49daccd11387c5f9a535a | https://github.com/sfzinstruments/karoryfer.swagbass/releases/download/v1.001/Karoryfer.Swagbass.v1.001.zip |
| dsmolken-double-bass (runner-up) | DSmolken.double_bass.v1.001.zip | 265232156 | 380986bb52ee6b6469d28e9089792a3ed37cbd163fe5a19160bf4f98785e7ccb | https://github.com/sfzinstruments/dsmolken.double-bass/releases/download/v1.001/DSmolken.double_bass.v1.001.zip |
| freepats-spanish-classical-guitar (runner-up) | SpanishClassicalGuitar-SFZ+FLAC-20190618.7z | 4713892 | 903916921a21662d2237ade7f0e98e55de93cb7b86da219e4e10f4ad385b8f5e | https://freepats.zenvoid.org/Guitar/SpanishClassicalGuitar/SpanishClassicalGuitar-SFZ+FLAC-20190618.7z |
| freepats-bass-yr-finger (runner-up) | FingerBassYR-SFZ+FLAC-20190930.7z | 3252347 | 36f87ec9eb086ef25050312522aacf71213c582f46989e0c5a12681304596587 | https://github.com/freepats/electric-bass-YR/releases/download/2019-09-30/FingerBassYR-SFZ+FLAC-20190930.7z |
| freepats-bass-yr-pick (runner-up) | PickedBassYR-SFZ+FLAC-20190930.7z | 2819607 | aa7650fc206a7ed83ecafa36a24572e1f4ea041938182b981bf111b99e1b8e85 | https://github.com/freepats/electric-bass-YR/releases/download/2019-09-30/PickedBassYR-SFZ+FLAC-20190930.7z |
| bjam-ella-gitauru (rejected: 16 kHz Ogg) | BJAM-5.26.04.rar | 241545374 | 7604ab82eb9e04ac829e264a60487fb15b497f51de5f194f20f5df832edf7482 | https://drive.google.com/file/d/1ekz211jPZlSYQTrBlYdWaIvhYKVpDZKX (MIT, from Malaclypse's catalogue document) |
| fluidr3-gm (last resort, not recommended) | FluidR3_GM.sf2 | 148340100 | ee55b45c09140617fbefc4818dfc050f6fea62ecf56b819cf27becbb8d06bed1 | https://github.com/jlearman/fluid-soundfont/releases/download/v3.2/FluidR3_GM.sf2 |
| unreal-koto (deleted: no redistribution) | Ui_KOTO.rar | 222005533 | 620e0136997c0ff437b8147eae369186e7a6c2a4103fd6bbcacf0f6d744fe214 | https://drive.google.com/uc?id=1gJLM4OhADQoTSusjra23xM1NIb2s5WFK |

## Not used, and why (so nobody looks again)

| Source | Why not |
|---|---|
| Philharmonia, Pianobook, Spitfire LABS, Decent Samples, SampleScience, 99Sounds, Orchestral Tools Strand | free to use, not to redistribute |
| GeneralUser GS | its licence says the origin of some samples is unknown |
| Sonatina Symphonic Orchestra, G-Town Church Sampling Project | CC Sampling Plus 1.0 |
| Project16 Rickenbacker 4001 (fingered, muted, slap) | CC BY-NC-SA 3.0, "not allowed to use this product in a sampling library" |
| Unreal Instruments (Koto, 1912, Standard Guitar, The Slapper) | the koto's own terms forbid modifying and redistributing; the others have no terms on their pages |
| Terkelsen's Mandolin, Ovation Guitar (6/12-string), Damien's Funky Guitar, Kastendieck Steel Drum, Terkelsen's Marimba | no licence (GigaSampler conversions) |
| FlameStudios Kay 5-String Banjo, FreePats FSS Steel-String | GPL-3.0, not CC0/CC-BY (lead may decide otherwise for the banjo) |
| MSLP Vibes (bandshed) | CC-BY 3.0 but one layer, 3 octaves: worse than VCSL |
| IRCAM OrchideaSOL, IDMT-SMT guitar/bass, RWC instrument sounds, NSynth | research or non-commercial terms, or 16 kHz |
| Freesound packs (quartertone classical guitar, pjcohen celesta and upright bass, Department64 mandolin, UbikPhonik music box, Macsat-Rd celesta) | licences fine (CC0 or CC-BY) but Freesound needs an account to download; not tried |
| musical-artifacts.com | behind a Cloudflare check; can't be read from here. Its licence fields are set by uploaders anyway |

## Read only: the electric pianos' second pass (epiano2), papers and a manual

Documents read for how the pickups work; no file of theirs goes into a pack or the repo (only numbers and
citations), so no licence is needed to use them. Each in its own folder under `sources/papers-epiano2/`.

| Folder | File | Bytes | sha256 | From |
|---|---|---|---|---|
| dafx17-pfeifle | DAFx17_paper_79.pdf | 1155447 | fd287f6f5e751f62b0c98a5df42a58de8599902d4e0ea164d9149f6591894301 | https://dafx.de/paper-archive/2017/papers/DAFx17_paper_79.pdf (F. Pfeifle, "Real-time physical model of a Wurlitzer and Rhodes electric piano", DAFx-17) |
| daga17-pfeifle | daga2017-000210.pdf | 5925350 | 51af417d7f04f9b6cfb3aff44051fac2acd7a8a79e5fabd233afb8aa5293e787 | https://pub.dega-akustik.de/DAGA_2017/data/articles/000210.pdf (F. Pfeifle, M. Münster, "Tone production of the Wurlitzer and Rhodes e-pianos", DAGA 2017) |
| wurlitzer-200a-service-manual | wurlitzer-200-200a-service-manual.pdf | 16084009 | 80e3a7c9933350c92b512e2bf4f52a60ed55523bf897a6439614a96d9c21da85 | https://static1.squarespace.com/static/581b462f5016e14ae76bd275/t/5ebb550ed544905f3db1d03a/1589335321798/wurlitzer-200-200a-service-manual.pdf (Wurlitzer's service manual, scanned by Tropical Fish) |
