# music2-packs

**In short:** music2's own recorded instruments, in 12 packs you can get from music2's library (⌘F, or `m2 pack get @m2/<name>`). This repo holds each pack's README, licence and instrument files, and the tools that made them. The recordings are in each pack's release download, not in the repo.

| Pack | Version | What it is | Instruments | Licence | Download |
|---|---|---|---|---|---|
| [`@m2/acoustic-drums`](packs/acoustic-drums) | 0.1.0 | A recorded acoustic drum kit for pop and rock: kick, snare, hi-hat, five toms, two crashes and a ride, every velocity layer and round robin kept (CC BY 4.0) | 6 | CC-BY-4.0 | 49 MB |
| [`@m2/basses`](packs/basses) | 0.1.1 | Recorded basses: a solid-body and a hollow-body bass played with the fingers, a pick bass and an upright bass (CC0) | 4 | CC0-1.0 | 37 MB |
| [`@m2/brass`](packs/brass) | 0.1.0 | Recorded orchestral brass: trumpet (sustain, short, muted), French horn, trombone and tuba (sustain, short), from VSCO 2 Community Edition | 9 | CC0-1.0 | 78 MB |
| [`@m2/classic-keys`](packs/classic-keys) | 0.1.0 | Harpsichord, pipe organ and upright piano, recorded (VCSL, CC0) | 6 | CC0-1.0 | 99 MB |
| [`@m2/grand-piano`](packs/grand-piano) | 0.2.0 | A recorded grand piano: the Salamander Grand Piano V3 (Yamaha C5), 8 velocity layers, tuned and evened (CC-BY 3.0) | 1 | CC-BY-3.0 | 49 MB |
| [`@m2/guitars`](packs/guitars) | 0.1.1 | Recorded guitars: steel-string, nylon, clean electric and 12-string, a 6-string banjo and a ukulele (CC0) | 6 | CC0-1.0 | 37 MB |
| [`@m2/hollow-body-guitars`](packs/hollow-body-guitars) | 0.1.0 | Karoryfer Samples' Black and Green Guitars: a Gretsch and a Höfner hollow-body, picked clean and muted (CC0) | 4 | CC0-1.0 | 63 MB |
| [`@m2/mallets`](packs/mallets) | 0.1.0 | Recorded mallet instruments: marimba, xylophone, vibraphone, glockenspiel, tubular bells, celesta and steel pan (VCSL, A Sampled Celesta, jSteelDrum: CC0 and public domain) | 7 | CC0-1.0 | 142 MB |
| [`@m2/orchestral-percussion`](packs/orchestral-percussion) | 0.1.0 | Recorded orchestral percussion: timpani (hits and rolls), a gong, a suspended cymbal, a triangle and a kit of the orchestra's drums and cymbals (VSCO 2 Community Edition and VCSL, CC0) | 6 | CC0-1.0 | 90 MB |
| [`@m2/strings`](packs/strings) | 0.1.1 | Recorded orchestral strings: violin, viola and cello sections (sustain, short, pizzicato), a solo violin, a double bass and a harp, from VSCO 2 Community Edition | 13 | CC0-1.0 | 67 MB |
| [`@m2/woodwinds`](packs/woodwinds) | 0.1.0 | Recorded woodwinds: flute, piccolo, oboe, clarinet and bassoon (sustain, short), a tenor sax (sustain, vibrato, short) and recorders (VSCO 2 Community Edition and VCSL, CC0) | 14 | CC0-1.0 | 111 MB |
| [`@m2/world`](packs/world) | 0.1.0 | Kalimba, mbira, balafon, dan tranh, sitar, harmonicas, ocarina, didgeridoo, strumstick, folk harp, hand chimes, bowed psaltery and hand percussion, recorded (VCSL and the Discord SFZ GM Bank, CC0) | 14 | CC0-1.0 | 111 MB |

Every recording is free to use, also in a song you sell. All but three are CC0 (public domain). The steel pan in `@m2/mallets` is under the Unlicense, also public domain. Two packs ask for a credit, as their READMEs say:

- `@m2/acoustic-drums` is Naked Drums by Wilkinson Audio, in kinwie's SFZ edition, under CC-BY 4.0.
- `@m2/grand-piano` is the Salamander Grand Piano V3 by Alexander Holm, under CC-BY 3.0. Its 0.1.0 also credits Markus Fiedler (retuning) and kinwie (SFZ), whose work it was made from; 0.2.0 is made from Alexander Holm's recordings alone.

Since 0.1.1, `@m2/guitars`, `@m2/basses` and `@m2/strings` keep their recordings as FLAC: the very same sound as 0.1.0, to the bit, in a smaller download.

## Words

| Word | Meaning |
|---|---|
| **pack** | a folder of instruments, sounds and samples that music2 can install |
| **release** | a download on this repo's Releases page: `<pack>-<version>`, holding `<pack>-<version>.tar.gz` |
| **FLAC** | a way to keep a recording that loses nothing (lossless): smaller than WAV, and the very same samples when played |
| **registry** | music2's list of packs, [BreadBowlAI/music2-registry](https://github.com/BreadBowlAI/music2-registry), which points at these releases |

## What is here

| Folder | What it holds |
|---|---|
| `packs/<name>/` | the pack's `README.md` (its instruments and credits), `LICENSE`, `m2pkg.toml` and `instruments/` |
| `tools/` | the scripts that chose, cut, tuned, levelled and checked the recordings: `guitars/` (guitars, basses, world, woodwinds, orchestral percussion), `mallets/`, `orchestra/` (strings, brass), `world/` (classic keys, hollow-body guitars), `kit/` (acoustic drums), `piano/` (grand piano 0.2.0), `flac/` (the FLAC copies of guitars, basses and strings 0.1.1, each checked sample by sample against its WAV) |
| `sources/` | every recording's source: where it came from, its licence, and its file's SHA-256: `sources.md` (the second round's guitars, basses, celesta, steel pan, sitar and the rest), `acoustic-drums.md`, `grand-piano.md` |

The tools ran on the project's build server and name its folders; they are a record of how each pack was made, not a one-click build.

## A new version of a pack

1. Change the pack, and raise its `version` in `m2pkg.toml`. A version, once listed, never changes.
2. From the folder that holds it: `tar -czf <name>-<version>.tar.gz --exclude='.*' <name>`.
3. Make the release `<name>-<version>` here, with that file.
4. List it: `m2 registry add` in a clone of the registry, then a pull request there ([its README](https://github.com/BreadBowlAI/music2-registry#readme)).

The tools are under MIT OR Apache-2.0, as music2 is. Each pack's own licence is in its folder.
