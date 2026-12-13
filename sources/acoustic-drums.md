# Sources of the recorded drum kit

**In short:** the kit is made from one source, Wilkinson Audio's Naked Drums (CC BY 4.0), in kinwie's SFZ edition on GitHub. Nothing in it was run: it is read as text and audio only. Written 2026-12-13 by the kit track.

## Naked Drums (chosen)

- **From:** https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums, branch `master`, commit `407732a548606ac715ad8f3fbac63d9f4df77c0d` (2021-08-15), downloaded as GitHub's archive of that branch.
- **Archive:** `/home/jerry/m2-runs/launch/pop/sources/naked-drums/NakedDrums-master.tar.gz`, 1,282,559,748 bytes, sha256 `4cba47421d7926481fe7b5e8d413f329b8eb4d3a85b661302c906388ffe7ec88`. Extracted to `sources/naked-drums/x/`.
- **Licence:** CC BY 4.0, read at the source: the repository's `README.md` ends "This work is licensed under a Creative Commons Attribution 4.0 International License" (with the link to https://creativecommons.org/licenses/by/4.0/), its `LICENSE` file is the full text of "Attribution 4.0 International", and GitHub reads the repository's licence as `CC-BY-4.0`. The SFZ files say "© Wilkinson Audio 2016". The full text is kept beside the archive as `sources/naked-drums/LICENSE-SOURCE.txt`, and in the pack as `LICENSE`.
- **Credit line:** "Naked Drums by Wilkinson Audio (CC BY 4.0), SFZ edition by kinwie: https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums".
- **What it holds** (measured): 3,840 FLAC files, 44.1 kHz, 24-bit (2,410 stereo, 1,430 mono), 1.28 GB. A Yamaha Recording Custom kit (cherry, Remo heads): 22-inch kick; 10, 12, 13, 14 and 16-inch toms; two snares (an Ayotte 14 x 5 and a Pearl 13 x 6.5); Sabian and Zildjian cymbals: hi-hat, ride (bow and bell), two crashes (edge and bell), two splashes, two chinas. Up to 16 microphone channels: kick in, sub-kick, snare top (two), snare bottom, a mic on each tom, hi-hat, ride, overheads (pair), close room, far rooms (pair), mid-side room (pair), wide cymbal pair. Through Neve 1073/1081, BAE 1073 and API 512 preamps.
- **Layers and takes:** 10 takes (round robin) of everything; kick and both snares 5 velocity layers; toms, hi-hat (closed, tight, half open, open), ride bow and crashes 3; splashes 2; side stick, hi-hat foot and ride bell 1. Each hit is one file per microphone, the files cut at the same moment, already in time with each other.
- **Its own player:** ARIA/sforzando SFZ v2 with `#define` and `#include`, a key switch between two hi-hat modes, CC-gated microphone layers; `Stereo/Naked Drums.sfz` plays every microphone at once, the default this mix starts from. No demo audio comes with it.
- **Notes for whoever uses it again:** the file names are scrambled (kinwie's codes; `TopOne_D3` is a tom, a ride and a cymbal depending on its folder of origin), so which microphone and piece a file is comes only from the SFZ's structure (`tools/sfzflat.py` flattens it, `tools/src.py` groups it). The close microphones and some rooms were normalised per layer; the SFZ's region volumes put them back in balance, and `amp_veltrack=99` gives the loudness, so a layer's files alone say little about how loud it should play.

## Why this one

| Source | Licence | What it is | Verdict |
|---|---|---|---|
| Wilkinson Audio Naked Drums | CC BY 4.0 | a studio kit through Neve and API preamps, 10 takes, up to 5 layers, 16 microphone channels | **Chosen**: the cleanest, most modern sound of the four, close-miked with a controlled room; the most takes and layers |
| DrumGizmo DRSKit | CC BY 4.0 | a kit for the DrumGizmo player, many hits each with its own strength but no layers as such, 13 channels | not taken: made for DrumGizmo's own way of picking hits; no tight or half-open hat split as clean |
| DrumGizmo MuldjordKit | CC BY 4.0 | a rock/metal kit recorded in a rehearsal room | not taken: a harder, roomier sound than pop wants |
| Karoryfer Gogodze Phu Vol II | CC0 | Karoryfer's own kit sounds | not taken: less of a standard pop kit than Naked Drums |

DrumGizmo's and Karoryfer's were judged from their repositories' layout and documentation only; nothing of theirs was downloaded.
