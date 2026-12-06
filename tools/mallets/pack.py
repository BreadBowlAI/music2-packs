"""Finish the @m2/mallets folder: m2pkg.toml, LICENSE (CC0 1.0, and the Unlicense for the steel pan's recordings)
and README.md (credits, every instrument with its layers and size, the choices, what was left out).

    python -I pack.py
"""
import json
import os
import re
import sys

import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import specs_mallets as S  # noqa: E402

WORK = os.path.dirname(HERE)
DEST = '/home/jerry/m2-runs/instruments/inst2/packs/mallets'
CC0 = '/home/jerry/m2-runs/instruments/world/src/vcsl-LICENSE'
UNLICENSE = S.PAN + '/LICENSE'
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

DESCRIPTION = ('Recorded mallet instruments: marimba, xylophone, vibraphone, glockenspiel, tubular bells, celesta and '
               'steel pan (VCSL, A Sampled Celesta, jSteelDrum: CC0 and public domain)')
TAGS = ['perc', 'bells', 'orchestral', 'jazz', 'cinematic', 'acoustic']
SOURCE = {'marimba': 'VCSL', 'xylophone': 'VCSL', 'vibraphone': 'VCSL', 'glockenspiel': 'VCSL',
          'tubular-bells': 'VCSL', 'celesta': 'A Sampled Celesta', 'steel-pan': 'jSteelDrum v2'}
LAYERS = {'marimba': 'soft, medium, loud', 'xylophone': 'pp, ff', 'vibraphone': 'soft mallets ×2, hard mallets ×2',
          'glockenspiel': 'soft, medium, loud', 'tubular-bells': 'soft, loud', 'celesta': 'one',
          'steel-pan': '5 zones, as its maker mapped them'}


def note(n):
    return f'{NAMES[n % 12]}{n // 12 - 1}'


def camel(s):
    return re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)


def manifest(deps):
    tags = ', '.join(json.dumps(t) for t in TAGS)
    return f'''[package]
name = "@m2/mallets"
version = "0.1.0"
license = "CC0-1.0"
description = {json.dumps(DESCRIPTION)}
authors = ["Versilian Studios (recordings)", "Neil Bickford (recordings)", "Jeff Learman (recordings)", "music2"]
repository = "https://github.com/BreadBowlAI/music2"
tags = [{tags}]

{deps}
'''


def licence():
    head = '''This pack's recordings come from three sources, each free for any use:

- marimba, xylophone, vibraphone, glockenspiel, tubular bells: the Versilian Community Sample Library (VCSL) by
  Sam Gossner / Versilian Studios LLC, under CC0 1.0 Universal (below);
- celesta: "A Sampled Celesta" by Neil Bickford, its audio under CC0 1.0 Universal (below);
- steel pan: jSteelDrum v2 by Jeff Learman, released into the public domain under The Unlicense (at the end).

music2's contributors' work on them (cutting, tuning, levels, mapping) is under CC0 1.0 Universal too, so the
whole pack is CC0-1.0.

================================================================================
CC0 1.0 Universal (VCSL, A Sampled Celesta, and this pack)
================================================================================

'''
    tail = '''
================================================================================
The Unlicense (jSteelDrum v2, the steel pan's recordings)
================================================================================

'''
    return head + open(CC0).read().rstrip() + '\n' + tail + open(UNLICENSE).read()


def main():
    deps = open(os.path.join(WORK, 'imported', 'marimba', 'm2pkg.toml')).read()
    deps = deps[deps.index('[dependencies]'):].strip()
    open(os.path.join(DEST, 'm2pkg.toml'), 'w').write(manifest(deps))
    open(os.path.join(DEST, 'LICENSE'), 'w').write(licence())
    rows, notes_import = [], []
    tot_disk = tot_mem = 0
    for sp in S.INSTRUMENTS:
        iid = sp['id']
        t = open(os.path.join(DEST, 'instruments', iid + '.toml')).read()
        rep = json.load(open(os.path.join(WORK, 'stage', iid, iid + '.json')))
        files = sorted(set(re.findall(r'^file = "(.*)"$', t, re.M)))
        disk = sum(os.path.getsize(os.path.join(DEST, f)) for f in files)
        mem = 0
        for f in files:
            i = sf.info(os.path.join(DEST, f))
            mem += i.frames * i.channels * 4
        tot_disk += disk
        tot_mem += mem
        keys = [list(map(int, k)) for k in re.findall(r'^keys = \[(\d+), (\d+)\]', t, re.M)]
        att = [r for r in rep['recordings'] if r['trigger'] == 'attack']
        recorded = sorted({r['note'] for r in att})
        ends = {'oneshot': 'rings out', 'gate': f"damped over {sp.get('release')} s"}[sp['mode']]
        rows.append(f"| {sp['label']} | `{camel(iid)}` | {SOURCE[iid]} | {len(recorded)}, {note(recorded[0])} to "
                    f"{note(recorded[-1])} | {note(min(k[0] for k in keys))} to {note(max(k[1] for k in keys))} | "
                    f"{rep['layers']} ({LAYERS[iid]}) | {rep['takes']} | {ends} | {len(files)} | {disk / 1e6:.1f} MB | "
                    f"{mem / 1e6:.0f} MB |")
        for l in rep.get('import', []):
            notes_import.append(f"- {sp['label']}: {l}")
    readme = f'''# Mallets

**In short:** recorded mallet instruments for music2: a marimba, a xylophone, a vibraphone, a glockenspiel,
tubular bells, a celesta and a steel pan. Real instruments, recorded, from three free libraries (CC0 and public
domain). {len(S.INSTRUMENTS)} instruments, {tot_disk / 1e6:.0f} MB on disk, about {tot_mem / 1e6:.0f} MB in memory
when every one is open.

In a song: `import {{ marimba, steelPan }} from "@m2/mallets/instruments";` (each instrument is named by its id in
camelCase: `marimba`, `xylophone`, `vibraphone`, `glockenspiel`, `tubularBells`, `celesta`, `steelPan`).

## Instruments

| Instrument | In code | Recorded from | Notes recorded | Keys it plays | Velocity layers | Takes (played in turn) | When a note ends | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}
| **All** | | | | | | | | | **{tot_disk / 1e6:.0f} MB** | **{tot_mem / 1e6:.0f} MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22).
"Rings out": the note plays to its natural end whatever its length, as on the real instrument. "Damped": the note
rings while it is held (or while the sustain pedal is down) and fades when it ends, as a damper pedal stops it.

## How each one plays

- **Marimba:** VCSL's concert marimba, played with outrigger mallets: 10 notes over five octaves, each soft, medium
  and loud (the harder, the brighter, as on the real one). Keys C2 to D7; C2 to E2 are F2 played lower. A note
  rings out (a marimba has no damper).
- **Xylophone:** VCSL's xylophone with medium mallets, the usual orchestral sound: 8 notes, pp and ff. Recorded
  about 15 cents sharp (an orchestra's A = 444 Hz); every bar is tuned to A = 440 here. It plays where it sounds
  (an octave above its written notes): F4 to C8, keys E4 to D8.
- **Vibraphone:** VCSL's vibraphone with the motor off: 11 notes, F3 to E6, four layers: soft mallets played softly
  and harder, then hard mallets played medium and hard, so playing harder sounds brighter. A note rings while it is
  held and fades over 1.2 s when it ends, as when the player lifts the damper pedal a little late; a MIDI sustain
  pedal holds the bars as the real pedal does. **No motor:** the recordings have no vibrato (the vibraphone's
  spinning fans); a tremolo effect after it gives one. A note rings 7 s at most (fading over its last 2 s).
- **Glockenspiel:** VCSL's glockenspiel: 6 notes, soft, medium and loud. It sounds two octaves above its written
  notes and plays where it sounds, G5 to C8 (keys E5 to D8). Recorded 8 to 24 cents sharp (more at the top);
  every bar is tuned. The loud layer has G#7 where the others have G7; each layer maps its own notes.
- **Tubular bells:** VCSL's Tubular Bells 2: the 11 white bells C4 to F5, soft and loud; black keys are the bell a
  semitone away. A bell's pitch is its strike note, which sits an octave under its 4th partial: measured so, a
  bell named C4 sounds C4 (the first round's VCSL build put them an octave high). A note rings while held and
  2.5 s more, as the player lets the damper up; it rings 10 s at most (fading over its last 3 s).
- **Celesta:** Neil Bickford's Mustel celesta, its tuned, denoised mix: 48 notes C4 to C8, one layer. A note
  rings while held and is damped over 0.4 s when it ends, as the celesta's felt dampers do; the key coming up
  knocks softly (36 dB under a note, as its maker set it). F5 is F#5 played a semitone down (the real F5 chimes,
  so its maker left it out). Recorded about 9 cents sharp on most notes; each is tuned. One layer, so velocity
  changes its level only.
- **Steel pan:** Jeff Learman's hand-made Trinidad tenor pan: 24 notes C4 to B5, five velocity zones as he mapped
  them (1-40, 41-64, 65-88, 89-112, 113-127), two takes of each played in turn: of the 2 to 4 he recorded, the two
  nearest their median loudness, then matched in level (he made every file as loud as it goes, so a weak hit would
  stick out). A note rings out. Each recording is tuned to its note (the pan's own tuning is up to 27 cents off on
  some notes). C6 to E6 are B5 played higher (he left out the pan's innermost notes); A3 to B3 are C4 played lower.
  His files end in their noise: each is faded out here.

## How it was made

- **From the recordings**, one SFZ for each instrument, written by a script (`tools/build.py` in music2's
  instruments work folder), then `m2 pack import-sfz`, then put into this pack with what the import can't know
  (description, tags, mode, release, velocity, voices, level).
- **Pitch:** every recording's pitch was measured (bars, plates and pans by their fundamental; tubular bells by
  their strike note) and each recording more than 1.5 cents off its note is tuned back with its region's `tune`.
- **Starts and ends:** the silence before each note is cut (2 ms kept, faded in; a file that starts on the sound
  is faded in over 0.5 ms, so no note clicks); its tail is cut where it has faded 60 dB or reached the
  recording's noise, and faded out (100 ms, or longer where a note is cut at its most).
- **Levels:** each note of a layer is moved halfway to the layer's average loudness (at most 6 dB), so a melody
  across the keys stays even; the velocity layers keep 3 to 5 dB apart, as music2's grand piano (4 to 5.5 dB)
  does. Each instrument's `level` makes the demo phrase play at about -22 LUFS with peaks under -3 dBFS, as
  the other recorded packs.
- **Files:** 16-bit WAV (TPDF dither) at each recording's own rate (44.1 kHz; the celesta 48 kHz), stereo; each
  made as loud as 16 bits allow, its region's `volume` giving its level back.

## Credits

- **VCSL** (marimba, xylophone, vibraphone, glockenspiel, tubular bells): the Versilian Community Sample Library by
  **Sam Gossner / Versilian Studios LLC**, <https://github.com/sgossner/VCSL>. CC0 1.0. Its marimba, xylophone,
  glockenspiel and tubular bells include the same recordings as VSCO 2 Community Edition's.
- **A Sampled Celesta** (celesta) by **Neil Bickford**, <https://gitlab.com/echoparallax/a-sampled-celesta>
  (commit 934c7fd6, "Celesta Tuned Denoised Mix"). Its audio is CC0 1.0 (its code MIT, not used here).
- **jSteelDrum v2** (steel pan) by **Jeff Learman**, <https://github.com/sfzinstruments/jlearman.SteelDrum>
  (commit dc15a36). The Unlicense: public domain.

Thank you all. music2's contributors cut, tuned, levelled and mapped them; that work is CC0 1.0 too.

## Licence

`license = "CC0-1.0"`. `LICENSE` holds CC0 1.0 (VCSL, the celesta, and this pack's own work) and The Unlicense
(the steel pan's recordings, public domain: it lets anyone use, change and share them, so they can be shared
here under CC0).

## What was left out, and why

- **VSCO 2 Community Edition's marimba, xylophone, glockenspiel and tubular bells** (in the first round's
  `@m2/orchestral-percussion`): they are the same recordings, byte for byte, as one layer of VCSL's (its loud
  marimba, its medium-mallet ff xylophone, its medium glockenspiel, 3 of its loud bells), so VCSL's, with all
  their layers, are used. VSCO's vibraphone is one note.
- **Xylophone with soft or hard mallets:** one mallet is kept (medium, the usual orchestral sound), so velocity is
  how hard it is played, not which mallet.
- **VCSL's other bells:** Tubular Bells 1 (9 notes, noisy, uneven layers); the bowed vibraphone.
- **Music box and crotales:** no recording with a licence that allows a pack was found.
- **Celesta:** its pedal and creak noises (the Sampler has no pedal sounds), and the second and third takes of
  some notes (only in its raw recordings, not denoised).
- **Steel pan:** the 3rd and 4th takes of some notes (memory: the two most alike are kept).
- **A marimba or vibraphone with every note recorded** (University of Iowa's): its terms aren't CC0 or CC-BY by
  name.

## What the import and the Sampler couldn't keep

- No blend between velocity layers (gap #22): a layer changes at its velocity's edge. The steel pan's maker
  blends his five; here they meet at the same edges without a blend.
- Takes play in turn, each key its own count (`turns = "key"`); the steel pan's maker plays his at random.
{chr(10).join(notes_import)}
'''
    open(os.path.join(DEST, 'README.md'), 'w').write(readme)
    print(f"mallets: {len(rows)} instruments, {tot_disk / 1e6:.0f} MB on disk, {tot_mem / 1e6:.0f} MB in memory")


if __name__ == '__main__':
    main()
