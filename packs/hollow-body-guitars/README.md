# Hollow-Body Guitars

**In short:** Karoryfer Samples' Black and Green Guitars: two hollow-body guitars, a green Gretsch Anniversary and a black Höfner Club, recorded note by note, picked clean and palm-muted (CC0).

In a song: `import { greenGuitar } from "@m2/hollow-body-guitars/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Velocity layers | Takes (round robin) | Keys | A held note | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
| Green Guitar | `green-guitar` | Karoryfer | 3 | 1 | E2–D6 | fades | 188 | 56.3 MB | 113 MB |
| Green Guitar (Muted) | `green-guitar-muted` | Karoryfer | 1 | 2 | E2–D6 | fades | 94 | 4.2 MB | 8 MB |
| Black Guitar | `black-guitar` | Karoryfer | 3 | 1 | E2–D6 | fades | 188 | 36.6 MB | 73 MB |
| Black Guitar (Muted) | `black-guitar-muted` | Karoryfer | 1 | 2 | E2–D6 | fades | 94 | 4.5 MB | 9 MB |
| **All** | | | | | | | | **102 MB** | **203 MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole, as 32-bit
numbers (gaps #22).

## What was changed from the SFZ

Each instrument is one of the library's own SFZ programs (`04-green_twang`, `05-green_staccato`,
`07-black_twang`, `08-black_staccato`), imported with `m2 pack import-sfz` through a copy beside its Programs
folder (its sample paths start `../Samples`, which an import may not leave). Then, by hand: 1 of each picked
note's 4 takes and 2 of each muted note's (memory); the release sounds 12.2 dB down, as the SFZ's Release volume control starts there; each
recording measured and tuned when more than 5 cents off; silence before each trimmed, the tail cut under
-60 dB; 16-bit.

## Credits

Recordings, photos and SFZ: Karoryfer Samples (Brian Wood), "Black And Green Guitars", CC0 1.0 (github.com/sfzinstruments/karoryfer.black-and-green-guitars). Imported for music2 with `m2 pack import-sfz`.

Licence: CC0-1.0 (public domain), in `LICENSE`.

## What was left out, and why

- The key-switch programs (01 to 03): a Sampler has no key switches, so each way of playing is its own instrument.
- Hammer-ons (06) and behind-the-bridge notes (09); the combo programs (10, 11: both guitars at once, which two tracks do).
- Feedback, the unison voices, tailpiece bends and the vibrato LFOs: each plays only with a controller moved, or is an SFZ feature the Sampler doesn't have.
- 3 of each picked note's 4 takes, and 2 of each muted note's 4 (memory).

## What the import and the Sampler couldn't keep

- Green Guitar: left out: 42 regions play a sound SFZ makes (*sine) rather than a recording
- Green Guitar: left out: 1980 regions play only with a controller moved (CC 100)
- Green Guitar: left out: 504 regions play only with a controller moved (CC 118)
- Green Guitar: left out: 190 regions play only with a controller moved (CC 29)
- Green Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (100%) follows a curve: soft notes are up to 42.1 dB louder than in SFZ
- Green Guitar: ignored, as music2 doesn't play them yet (regions that have each): amp_velcurve_42 (168), amp_velcurve_84 (168), ampeg_decay (504), ampeg_decay_curvecc70 (504), ampeg_decay_oncc70 (504), ampeg_hold (504), ampeg_hold_curvecc70 (504), ampeg_hold_oncc70 (504), ampeg_sustain (504), ampeg_sustain_curvecc70 (504), ampeg_sustain_oncc70 (504), amplitude_cc27 (188), bend_down (692), bend_smooth (692), bend_up (692), lfo01_delay_oncc116 (692), lfo01_freq (692), lfo01_freq_oncc114 (692), lfo01_pitch_oncc112 (692), lfo02_delay_oncc116 (692), lfo02_freq (692), lfo02_freq_oncc114 (692), lfo02_phase (692), lfo02_pitch_oncc111 (692), lfo02_pitch_oncc113 (504), lfo03_freq (692), lfo03_freq_lfo01_oncc117 (692), lfo03_freq_lfo02_oncc117 (692), lfo03_freq_oncc117 (692), lfo03_phase (692), lfo03_phase_oncc131 (692), lfo03_pitch_oncc117 (692), lfo03_wave (692), lfo04_freq (692), lfo04_freq_lfo3_oncc117 (692), lfo04_freq_oncc117 (692), lfo04_freq_oncc136 (692), lfo04_phase (692), lfo04_phase_oncc131 (692), lfo04_pitch_oncc117 (692), lfo04_wave (692), pitcheg_delay_oncc116 (692), pitcheg_depth_oncc111 (692), rt_decay (188)
- Green Guitar: ignored: <control> opcodes music2 doesn't read: label_cc100, label_cc101, label_cc102, label_cc111, label_cc112, label_cc113, label_cc114, label_cc116, label_cc117, label_cc118, label_cc27, label_cc29, label_cc70
- Green Guitar: ignored: 5 <curve> sections
- Green Guitar (Muted): left out: 752 regions play only with a controller moved (CC 100)
- Green Guitar (Muted): left out: 188 regions play only with a controller moved (CC 118)
- Green Guitar (Muted): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (100%) follows a curve: soft notes are up to 42.1 dB louder than in SFZ
- Green Guitar (Muted): ignored, as music2 doesn't play them yet (regions that have each): bend_down (188), bend_smooth (188), bend_up (188), lfo01_delay_oncc116 (188), lfo01_freq (188), lfo01_freq_oncc114 (188), lfo01_pitch_oncc112 (188), lfo02_delay_oncc116 (188), lfo02_freq (188), lfo02_freq_oncc114 (188), lfo02_phase (188), lfo02_pitch_oncc111 (188), lfo02_pitch_oncc113 (188), lfo03_freq (188), lfo03_freq_lfo01_oncc117 (188), lfo03_freq_lfo02_oncc117 (188), lfo03_freq_oncc117 (188), lfo03_phase (188), lfo03_phase_oncc131 (188), lfo03_pitch_oncc117 (188), lfo03_wave (188), lfo04_freq (188), lfo04_freq_lfo3_oncc117 (188), lfo04_freq_oncc117 (188), lfo04_freq_oncc136 (188), lfo04_phase (188), lfo04_phase_oncc131 (188), lfo04_pitch_oncc117 (188), lfo04_wave (188), pitcheg_delay_oncc116 (188), pitcheg_depth_oncc111 (188)
- Green Guitar (Muted): ignored: <control> opcodes music2 doesn't read: label_cc100, label_cc101, label_cc102, label_cc111, label_cc112, label_cc113, label_cc114, label_cc116, label_cc117, label_cc118
- Black Guitar: left out: 42 regions play a sound SFZ makes (*sine) rather than a recording
- Black Guitar: left out: 1980 regions play only with a controller moved (CC 100)
- Black Guitar: left out: 504 regions play only with a controller moved (CC 118)
- Black Guitar: left out: 190 regions play only with a controller moved (CC 29)
- Black Guitar: changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (100%) follows a curve: soft notes are up to 42.1 dB louder than in SFZ
- Black Guitar: ignored, as music2 doesn't play them yet (regions that have each): amp_velcurve_42 (168), amp_velcurve_84 (168), ampeg_decay (504), ampeg_decay_curvecc70 (504), ampeg_decay_oncc70 (504), ampeg_hold (504), ampeg_hold_curvecc70 (504), ampeg_hold_oncc70 (504), ampeg_sustain (504), ampeg_sustain_curvecc70 (504), ampeg_sustain_oncc70 (504), amplitude_cc27 (188), bend_down (692), bend_smooth (692), bend_up (692), lfo01_delay_oncc116 (692), lfo01_freq (692), lfo01_freq_oncc114 (692), lfo01_pitch_oncc112 (692), lfo02_delay_oncc116 (692), lfo02_freq (692), lfo02_freq_oncc114 (692), lfo02_phase (692), lfo02_pitch_oncc111 (692), lfo02_pitch_oncc113 (504), lfo03_freq (692), lfo03_freq_lfo01_oncc117 (692), lfo03_freq_lfo02_oncc117 (692), lfo03_freq_oncc117 (692), lfo03_phase (692), lfo03_phase_oncc131 (692), lfo03_pitch_oncc117 (692), lfo03_wave (692), lfo04_freq (692), lfo04_freq_lfo3_oncc117 (692), lfo04_freq_oncc117 (692), lfo04_freq_oncc136 (692), lfo04_phase (692), lfo04_phase_oncc131 (692), lfo04_pitch_oncc117 (692), lfo04_wave (692), pitcheg_delay_oncc116 (692), pitcheg_depth_oncc111 (692), rt_decay (188)
- Black Guitar: ignored: <control> opcodes music2 doesn't read: label_cc100, label_cc101, label_cc102, label_cc111, label_cc112, label_cc113, label_cc114, label_cc116, label_cc117, label_cc118, label_cc27, label_cc29, label_cc70
- Black Guitar: ignored: 5 <curve> sections
- Black Guitar (Muted): left out: 752 regions play only with a controller moved (CC 100)
- Black Guitar (Muted): left out: 188 regions play only with a controller moved (CC 118)
- Black Guitar (Muted): changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (100%) follows a curve: soft notes are up to 42.1 dB louder than in SFZ
- Black Guitar (Muted): ignored, as music2 doesn't play them yet (regions that have each): bend_down (188), bend_smooth (188), bend_up (188), lfo01_delay_oncc116 (188), lfo01_freq (188), lfo01_freq_oncc114 (188), lfo01_pitch_oncc112 (188), lfo02_delay_oncc116 (188), lfo02_freq (188), lfo02_freq_oncc114 (188), lfo02_phase (188), lfo02_pitch_oncc111 (188), lfo02_pitch_oncc113 (188), lfo03_freq (188), lfo03_freq_lfo01_oncc117 (188), lfo03_freq_lfo02_oncc117 (188), lfo03_freq_oncc117 (188), lfo03_phase (188), lfo03_phase_oncc131 (188), lfo03_pitch_oncc117 (188), lfo03_wave (188), lfo04_freq (188), lfo04_freq_lfo3_oncc117 (188), lfo04_freq_oncc117 (188), lfo04_freq_oncc136 (188), lfo04_phase (188), lfo04_phase_oncc131 (188), lfo04_pitch_oncc117 (188), lfo04_wave (188), pitcheg_delay_oncc116 (188), pitcheg_depth_oncc111 (188)
- Black Guitar (Muted): ignored: <control> opcodes music2 doesn't read: label_cc100, label_cc101, label_cc102, label_cc111, label_cc112, label_cc113, label_cc114, label_cc116, label_cc117, label_cc118
