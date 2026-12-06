# Grand Piano

**In short:** a music2 pack made by `m2 pack import-sfz` from `Salamander Grand Piano Lite.sfz`: one instrument, `@m2/grand-piano:grand-piano`, in `instruments/grand-piano.toml`, playing 208 recordings in `samples/`.

In a song: `import { grandPiano } from "@m2/grand-piano/instruments";`

## Credits

From the SFZ file:

> Salamander Grand Piano V3, lite: 4 of its 16 velocity layers, natural tuning, notes cut at
> 10 s with a 2 s fade, and its release sounds. Made for music2 from the SFZ set by
> Alexander Holm (recordings), Markus Fiedler (retuning) and kinwie (SFZ). CC-BY 3.0.

`level` (-8 dB) and `release` (1 s) were set by hand after the import: the lite SFZ gives neither; 1 s is the full Salamander SFZ's own release where its knob starts, and -8 dB keeps a loud chord under 0 dB.

Licence: CC-BY-3.0, in `LICENSE`.

## What the import couldn't keep

- changed: 88 regions have their own amp_veltrack (82%): the instrument's velocity is 73% for all
- changed: velocity changes the level on a straight line here, where SFZ's amp_veltrack (73%) follows a curve: soft notes are up to 3.3 dB louder than in SFZ
