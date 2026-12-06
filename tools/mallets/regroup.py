"""Each instrument once, in its family's pack (design §3): make inst2/packs/orchestral-percussion and
inst2/packs/woodwinds from the first round's folders, which stay as they are (copied, never edited in place:
their files are hard links into the first round's registry sources).

  @m2/orchestral-percussion: VSCO 2 CE's timpani, timpani roll and kit stay; its glockenspiel, xylophone, marimba
      and tubular bells go (to @m2/mallets, made from VCSL's, which hold the same recordings and more layers);
      VCSL's gong, suspended cymbal and triangle come in from @m2/orchestral-extras.
  @m2/woodwinds: VSCO 2 CE's five winds stay; VCSL's tenor sax (three ways) and recorder come in from
      @m2/orchestral-extras, the saxes renamed as the pack names its instruments ("Flute (sustain)").
  @m2/orchestral-extras: gone.

    python -I regroup.py
"""
import json
import math
import os
import re
import shutil
import sys

import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ORCH = '/home/jerry/m2-runs/instruments/orch/packs'
EXTRAS = '/home/jerry/m2-runs/instruments/world/packs/orchestral-extras'
DEST = '/home/jerry/m2-runs/instruments/inst2/packs'
VSCO_LICENCE = '/home/jerry/m2-runs/instruments/orch/src/vsco/LICENSE'
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# id in the first round -> (id here, label here)
RENAME = {'tenor-sax': ('tenor-sax-sustain', 'Tenor Sax (sustain)'),
          'tenor-sax-vibrato': ('tenor-sax-vibrato', 'Tenor Sax (vibrato)'),
          'tenor-sax-staccato': ('tenor-sax-short', 'Tenor Sax (short)'),
          'recorder': ('recorder', 'Recorder'),
          'gong': ('gong', 'Gong'), 'triangle': ('triangle', 'Triangle'),
          'suspended-cymbal': ('suspended-cymbal', 'Suspended Cymbal')}

PACKS = {
    'orchestral-percussion': dict(
        drop=['glockenspiel', 'xylophone', 'marimba', 'tubular-bells'],
        add=['gong', 'suspended-cymbal', 'triangle'],
        label='Orchestral Percussion',
        description='Recorded orchestral percussion: timpani (hits and rolls), a gong, a suspended cymbal, a triangle '
                    'and a kit of the orchestra\'s drums and cymbals (VSCO 2 Community Edition and VCSL, CC0)',
        tags=['perc', 'drums', 'cymbal', 'orchestral', 'cinematic', 'classical'],
        order=['timpani', 'timpani-roll', 'orchestral-kit', 'gong', 'suspended-cymbal', 'triangle'],
        in_short='the orchestra\'s percussion: timpani (hits and rolls), a gong, a suspended cymbal, a triangle, and a '
                 'kit of the orchestra\'s drums and cymbals on one keyboard. Recorded, from VSCO 2 Community Edition and '
                 'the Versilian Community Sample Library (both CC0: free for any use). The mallets (glockenspiel, '
                 'xylophone, marimba, vibraphone, tubular bells) are in `@m2/mallets`.',
        first='timpani'),
    'woodwinds': dict(
        drop=[],
        add=['tenor-sax', 'tenor-sax-vibrato', 'tenor-sax-staccato', 'recorder'],
        label='Woodwinds',
        description='Recorded woodwinds: flute, piccolo, oboe, clarinet and bassoon (sustain, short), a tenor sax '
                    '(sustain, vibrato, short) and recorders (VSCO 2 Community Edition and VCSL, CC0)',
        tags=['woodwind', 'orchestral', 'classical', 'cinematic', 'jazz', 'acoustic'],
        order=['flute-sustain', 'flute-short', 'piccolo-sustain', 'piccolo-short', 'oboe-sustain', 'oboe-short',
               'clarinet-sustain', 'clarinet-short', 'bassoon-sustain', 'bassoon-short', 'tenor-sax-sustain',
               'tenor-sax-vibrato', 'tenor-sax-short', 'recorder'],
        in_short='the woodwinds: the orchestra\'s flute, piccolo, oboe, clarinet and bassoon, each held (sustain) and '
                 'short, and a tenor sax (held, with vibrato, short) and baroque recorders. Recorded, from VSCO 2 '
                 'Community Edition and the Versilian Community Sample Library (both CC0: free for any use).',
        first='flute-sustain'),
}


def note(n):
    return f'{NAMES[n % 12]}{n // 12 - 1}'


def camel(s):
    return re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)


def facts(pack_dir, iid):
    """What a data instrument plays, read from its toml and files."""
    t = open(os.path.join(pack_dir, 'instruments', iid + '.toml')).read()
    head = t.split('[[region]]')[0]
    blocks = t.split('[[region]]')[1:]
    files = sorted({re.search(r'^file = "(.*)"$', b, re.M).group(1) for b in blocks})
    disk = sum(os.path.getsize(os.path.join(pack_dir, f)) for f in files)
    mem = 0
    for f in files:
        i = sf.info(os.path.join(pack_dir, f))
        mem += i.frames * i.channels * 4
    keys = [tuple(map(int, k)) for k in re.findall(r'^keys = \[(\d+), (\d+)\]', t, re.M)]
    # layers: the most velocity ranges one key has (a kit's pieces each have their own)
    per_key = {}
    for b in blocks:
        k = re.search(r'^keys = \[(\d+), (\d+)\]', b, re.M)
        v = re.search(r'^velocity = \[(\d+), (\d+)\]', b, re.M)
        if k and not re.search(r'^trigger = "release"', b, re.M):
            per_key.setdefault(k.groups(), set()).add(v.groups() if v else ('1', '127'))
    vels = max(per_key.values(), key=len)
    rr = [int(x) for x in re.findall(r'^round_robin = \[\d+, (\d+)\]', t, re.M)]
    mode = re.search(r'^mode = "(\w+)"', head, re.M).group(1)
    looped = any(re.search(r'^loop = ', b, re.M) for b in blocks)
    plays = 'held, looped' if looped else ('plays to its end' if mode == 'oneshot' else 'fades when let go')
    return dict(label=re.search(r'^label = "(.*)"$', head, re.M).group(1), files=len(files), disk=disk, mem=mem,
                lo=min(k[0] for k in keys), hi=max(k[1] for k in keys), layers=max(1, len(vels)),
                takes=max(rr) if rr else 1, plays=plays)


def old_import_lines(readme, labels):
    """The first round's 'what the import said' lines for these instruments' labels."""
    out = []
    for line in open(readme).read().splitlines():
        m = re.match(r'- (.*?): (changed|left out|ignored)', line)
        if m and m.group(1) in labels:
            out.append(line)
    return out


def copy_pack(name, spec):
    src = os.path.join(ORCH, name)
    dest = os.path.join(DEST, name)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(os.path.join(dest, 'instruments'))
    os.makedirs(os.path.join(dest, 'samples'))
    kept = []
    for f in sorted(os.listdir(os.path.join(src, 'instruments'))):
        iid = f[:-5]
        if iid in spec['drop']:
            continue
        shutil.copyfile(os.path.join(src, 'instruments', f), os.path.join(dest, 'instruments', f))
        shutil.copytree(os.path.join(src, 'samples', iid), os.path.join(dest, 'samples', iid), copy_function=shutil.copyfile)
        kept.append(iid)
    added = []
    for old in spec['add']:
        new, label = RENAME[old]
        t = open(os.path.join(EXTRAS, 'instruments', old + '.toml')).read()
        t = t.replace(f'samples/{old}/', f'samples/{new}/')
        t = re.sub(r'^label = ".*"$', f'label = {json.dumps(label)}', t, count=1, flags=re.M)
        if new != old:
            t = t.replace(f'# Made by `m2 pack import-sfz` from {old}.sfz.',
                          f'# Made by `m2 pack import-sfz` from {old}.sfz (in the first round\'s @m2/orchestral-extras, as `{old}`).')
        open(os.path.join(dest, 'instruments', new + '.toml'), 'w').write(t)
        shutil.copytree(os.path.join(EXTRAS, 'samples', old), os.path.join(dest, 'samples', new), copy_function=shutil.copyfile)
        added.append(new)
    return src, dest, kept, added


def fill_holes(pack, iid):
    """Keys a layer has no recording for (the first round mapped each layer's own notes, so a layer with fewer notes
    left soft notes at the ends silent): they play the nearest layer's recording there, its level moved by the two
    layers' difference (their recordings' median peaks), as the orch track's borrowed layers do."""
    import coverage
    import numpy as np
    d = os.path.join(DEST, pack)
    p = os.path.join(d, 'instruments', iid + '.toml')
    t = open(p).read()
    holes = coverage.holes(pack, iid)
    if not holes:
        return 0
    blocks = t.split('[[region]]')[1:]

    def field(b, k):
        m = re.search(rf'^{k} = \[(\d+), (\d+)\]', b, re.M)
        return (int(m.group(1)), int(m.group(2))) if m else None

    def vol(b):
        m = re.search(r'^volume = (-?[\d.]+)', b, re.M)
        return float(m.group(1)) if m else 0.0

    def peak(b):
        f = re.search(r'^file = "(.*)"$', b, re.M).group(1)
        x, _ = sf.read(os.path.join(d, f), always_2d=True)
        return 20 * math.log10(float(np.abs(x).max())) + vol(b)

    layers = sorted({field(b, 'velocity') for b in blocks if field(b, 'velocity')})
    level = {L: float(np.median([peak(b) for b in blocks if field(b, 'velocity') == L])) for L in layers}
    added = []
    for key, (v0, v1, n) in sorted(holes.items()):
        want = next(L for L in layers if L[0] <= v0 <= L[1])
        # the nearest layer that has this key
        have = [b for b in blocks if field(b, 'keys')[0] <= key <= field(b, 'keys')[1] and field(b, 'velocity') != want]
        src = min(have, key=lambda b: abs(layers.index(field(b, 'velocity')) - layers.index(want)))
        L = field(src, 'velocity')
        nb = re.sub(r'^keys = \[\d+, \d+\]$', f'keys = [{key}, {key}]', src, count=1, flags=re.M)
        nb = re.sub(r'^velocity = \[\d+, \d+\]$', f'velocity = [{want[0]}, {want[1]}]', nb, count=1, flags=re.M)
        v = round(vol(src) + level[want] - level[L], 2)
        nb = re.sub(r'^volume = -?[\d.]+$', f'volume = {v:g}', nb, count=1, flags=re.M) if re.search(r'^volume = ', nb, re.M) \
            else nb.rstrip('\n') + f'\nvolume = {v:g}\n\n'
        added.append(nb if nb.endswith('\n\n') else nb.rstrip('\n') + '\n\n')
    with open(p, 'w') as f:
        f.write(t.rstrip('\n') + '\n\n' + ''.join('[[region]]' + b for b in added).rstrip('\n') + '\n')
    return len(added)


def licence():
    return '''The recordings in this pack come from two libraries by Versilian Studios, both under CC0 1.0 Universal (below):
VSCO 2 Community Edition and the Versilian Community Sample Library (VCSL). music2's contributors' work on them
(cutting, tuning, looping, levels, mapping) is under CC0 1.0 Universal too.

''' + open(VSCO_LICENCE).read()


def manifest(name, spec):
    return f'''[package]
name = "@m2/{name}"
version = "0.1.0"
license = "CC0-1.0"
description = {json.dumps(spec['description'])}
authors = ["Versilian Studios (recordings)", "music2"]
repository = "https://github.com/BreadBowlAI/music2"
tags = [{', '.join(json.dumps(t) for t in spec['tags'])}]

[dependencies]
# As `m2 pack import-sfz` writes them: data instruments, played by std's Sampler.
"@m2/core" = "2"
std = "0.10"
'''


VSCO_HOW = '''- **VSCO 2 CE's instruments** ({vsco}) were made by the first round's orchestra track: a script read each file's
  name (note, velocity layer, take), measured each recording's pitch and tuned it back when more than 5 cents off,
  trimmed the silence before it and faded its end, found a loop in each held note (crossfaded, so it holds with no
  click), wrote an SFZ for each instrument, then `m2 pack import-sfz`. Their levels: a mezzo-forte note (velocity
  80) of each about -20 LUFS on its own, with a full-velocity note under -2 dBFS and a 3-note chord at velocity 0.8
  unclipped; the velocity layers 3 to 6 dB apart.'''
VCSL_HOW = '''- **VCSL's instruments** ({vcsl}) were made by the first round's VCSL track the same way (pitch measured and tuned
  to within 5 cents, silence trimmed, tails cut where they fade 54 to 60 dB under their peak, loops in held notes),
  and levelled so a short phrase plays at about -22 LUFS with peaks under -3 dBFS, as the grand piano does. They
  came into this pack unchanged in their sound{renamed}.'''
RETUNED = '''- **Silent notes filled:** the first round's Tenor Sax (short) played nothing below velocity 64 on F2 to A#2 and
  F6 to G#6 (its soft layer has fewer notes); those keys now play its loud recording there, 5 dB softer.
- **Tuning checked again** when they moved here: each recording's pitch was measured three ways (the spectrum's peak,
  a pitch track, and the fundamental's frequency moment by moment, which a vibrato doesn't fool), its `tune`
  applied. Where all three agree it was more than 3 cents off, its `tune` is set right: 20 recordings (8 of the
  recorder's, 4 of the vibrato sax's, 8 of the short sax's; the first round had turned two vibrato notes the wrong
  way, 12 and 16 cents sharp). Where they disagree (the short sax's 0.2 s notes, which scoop up into their pitch,
  and some vibrato notes) the first round's tuning is kept.'''


def readme(name, spec, dest, kept, added, src):
    rows, tot_disk, tot_mem = [], 0, 0
    for iid in sorted(kept + added, key=spec['order'].index):
        f = facts(dest, iid)
        tot_disk += f['disk']
        tot_mem += f['mem']
        source = 'VCSL' if iid in added else 'VSCO 2 CE'
        rows.append(f"| {f['label']} | `{camel(iid)}` | {source} | {f['plays']} | {note(f['lo'])} to {note(f['hi'])} | "
                    f"{f['layers']} | {f['takes']} | {f['files']} | {f['disk'] / 1e6:.1f} MB | {f['mem'] / 1e6:.0f} MB |")
    old_readme = open(os.path.join(src, 'README.md')).read()
    parts = [f"# {spec['label']}", '', f"**In short:** {spec['in_short']} {len(kept) + len(added)} instruments, "
             f"{tot_disk / 1e6:.0f} MB on disk, about {tot_mem / 1e6:.0f} MB in memory when every one is open.", '',
             f"In a song: `import {{ {camel(spec['first'])} }} from \"@m2/{name}/instruments\";` (each instrument is named "
             'by its id in camelCase). Each way of playing is its own instrument (the Sampler has no key switches).', '',
             '## Instruments', '',
             '| Instrument | In code | Recorded from | Plays | Keys | Velocity layers | Takes (round robin) | Recordings | On disk | In memory |',
             '|---|---|---|---|---|---|---|---|---|---|'] + rows + [
             f"| **All** | | | | | | | | **{tot_disk / 1e6:.0f} MB** | **{tot_mem / 1e6:.0f} MB** |", '',
             '"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole (gap #22).', '']
    if name == 'orchestral-percussion':
        kit = old_readme[old_readme.index("## The kit's keys"):old_readme.index('## How it was made')].rstrip()
        kit = kit.replace('(C1 is MIDI note 36)', '(C2 is MIDI note 36; C4, middle C, is 60)')
        parts += [kit, '',
                  '## The gong\'s, cymbal\'s and triangle\'s keys', '',
                  'Each plays a different sound on each key, from C4 (middle C):', '',
                  '- **Gong:** C4 a hit, soft to very loud (4 layers); D4 a second gong; E4 a scrape.',
                  '- **Suspended Cymbal:** C4 a soft-mallet hit, D4 a stick hit, E4 the bell, F4 a roll, G4 and A4 a swell '
                  'of 2 and 4 s, B4 bowed, C5 a scrape.',
                  '- **Triangle:** C4 open hit, D4 muted hit, E4 a hit muted by a finger, F4 a roll.', '',
                  'The kit\'s gong (A#2) and its suspended cymbal hits are the same recordings as the Gong\'s and the '
                  'Suspended Cymbal\'s (VCSL includes VSCO 2 CE\'s recordings): the kit puts one of each on its General '
                  'MIDI key beside the drums; the instruments play more ways of playing them.', '']
    vsco = ', '.join(facts(dest, i)['label'] for i in sorted(kept, key=spec['order'].index))
    vcsl = ', '.join(facts(dest, i)['label'] for i in sorted(added, key=spec['order'].index))
    renamed = ''
    if name == 'woodwinds':
        renamed = ('; the saxes were renamed as this pack names its instruments (`tenorSax` is `tenorSaxSustain`, '
                   '`tenorSaxStaccato` is `tenorSaxShort`)')
    parts += ['## How it was made', '', VSCO_HOW.format(vsco=vsco), VCSL_HOW.format(vcsl=vcsl, renamed=renamed)]
    if name == 'woodwinds':
        parts.append(RETUNED)
    parts += [
              '- **Files:** 16-bit WAV at 44.1 kHz (the recordings\' own rate), stereo, each made as loud as 16 bits allow, its '
              'region\'s `volume` giving its level back.', '']
    if name == 'woodwinds':
        parts += ['## The saxes and recorders', '',
                  '- **Tenor sax:** three instruments, one way of playing each: held (straight tone, two layers), held with '
                  'a jazz vibrato, and short notes for riffs and stabs (two layers). Held notes loop in their steady part '
                  'and stop over 0.12 s when let go, as the player stops the breath.',
                  '- **Recorder:** one instrument from four baroque recorders, each playing the notes below the next one\'s '
                  'lowest: bass, tenor, alto, then soprano (D3 to E7). Let go over 0.1 s.', '']
    parts += ['## Credits', '',
              '- **VS Chamber Orchestra: Community Edition (VSCO 2 CE)** by **Versilian Studios**: recorded by **Sam '
              'Gossner** and Simon Dalzell, sample cutting by Elan Hickler / Soundemote. <https://github.com/sgossner/VSCO-2-CE>. '
              'CC0 1.0.',
              '- **Versilian Community Sample Library (VCSL)** by **Sam Gossner / Versilian Studios LLC**. '
              '<https://github.com/sgossner/VCSL>. CC0 1.0.', '',
              'Anyone may use them for anything (`LICENSE`). Thank you, Versilian Studios. Prepared for music2 by music2\'s '
              'contributors; this pack is CC0 1.0 too.', '',
              '## What it leaves out', '']
    if name == 'orchestral-percussion':
        parts += ['- **The mallets** (glockenspiel, xylophone, marimba, tubular bells), which the first round had here: they '
                  'are in `@m2/mallets`, made from VCSL\'s, which hold these same recordings (byte for byte) and more '
                  'velocity layers. One of each instrument, in its family\'s pack.',
                  '- Congas, bongos and other Latin drums, the alien and zap effects, the bowed cymbal: not orchestral.',
                  '- VCSL\'s Gong 2 (MP3 only, which music2 doesn\'t read), Triangles 1 and 3 (one triangle kept), '
                  'Suspended Cymbal 2 (one kept), its other bowed notes and its 1.5 s and 7.5 s swells.',
                  '- No crossfade between velocity layers (gap #22).']
    else:
        parts += ['- Flute (sustain): its soft layer is the straight (no vibrato) recording and its loud layer the vibrato '
                  'one: VSCO 2 CE has one vibrato layer.',
                  '- Piccolo: VSCO 2 CE has 5 notes of it, so each recording plays up to 4 notes away.',
                  '- Flute (short): VSCO 2 CE\'s staccato flute starts at A4, so it plays from G4 (the sustained flute from A#3).',
                  '- Clarinet: VSCO 2 CE\'s recordings named F#5 sound F (measured), so they play as F; F# is the F or G next to it.',
                  '- Oboe straight (no vibrato), bassoon with vibrato and the flute\'s expressive vibrato: left out, the ones '
                  'kept are the usual sound.',
                  '- VCSL\'s saxello, and the recorders\' short and vibrato notes.',
                  '- Other saxophones (alto, soprano, baritone): no free recording was found with a licence that allows a pack.',
                  '- No legato, no crossfade between velocity layers, no key switches (gap #22).']
    labels_old = {facts(src, i)['label'] for i in kept}
    lines = old_import_lines(os.path.join(src, 'README.md'), labels_old)
    ex_lines = old_import_lines(os.path.join(EXTRAS, 'README.md'), {open(os.path.join(EXTRAS, 'instruments', o + '.toml')).read()
                                                                     .split('label = "')[1].split('"')[0] for o in spec['add']})
    for o in spec['add']:
        old_label = open(os.path.join(EXTRAS, 'instruments', o + '.toml')).read().split('label = "')[1].split('"')[0]
        ex_lines = [l.replace(f'- {old_label}:', f'- {RENAME[o][1]}:') if l.startswith(f'- {old_label}:') else l for l in ex_lines]
    parts += ['', '## What the import said', ''] + lines + ex_lines + ['']
    open(os.path.join(dest, 'README.md'), 'w').write('\n'.join(parts))
    return tot_disk, tot_mem


def main():
    import tunecheck
    for name, spec in PACKS.items():
        src, dest, kept, added = copy_pack(name, spec)
        if name == 'woodwinds':
            # the moved winds' regions that three measures agree are more than 3 cents off: their `tune` set right
            for iid in added:
                tunecheck.check(name, iid, 5.0, fix=True)
                n = fill_holes(name, iid)
                if n:
                    print(f'{iid}: {n} silent keys filled from the nearest layer')
        open(os.path.join(dest, 'm2pkg.toml'), 'w').write(manifest(name, spec))
        open(os.path.join(dest, 'LICENSE'), 'w').write(licence())
        disk, mem = readme(name, spec, dest, kept, added, src)
        print(f'{name}: kept {kept}, added {added}; {disk / 1e6:.0f} MB on disk, {mem / 1e6:.0f} MB in memory')


if __name__ == '__main__':
    main()
