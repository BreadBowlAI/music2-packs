"""A scratch demo song that plays instruments of a pack one after another, each the first round's phrase: six
notes low to high and soft to hard, a chord at velocity 0.8, a held note let go, and room for its tail. An
unpitched instrument (a sound a key: gong, triangle, cymbal) plays each of its keys soft, medium and hard.
Writes songs/<pack>-demo/ and its sections.json (where each instrument plays, in seconds).

    python -I demo.py <pack> [id ...]       (no ids: every instrument of the pack)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'
BPM = 120
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
# A sound a key, not notes: their keys are each played soft, medium and hard.
KITS = {'gong', 'triangle', 'suspended-cymbal', 'orchestral-kit'}
TAIL = {'gong': 22, 'suspended-cymbal': 16, 'triangle': 12, 'tubular-bells': 12, 'vibraphone': 10, 'glockenspiel': 10,
        'orchestral-kit': 20}


def note(n):
    return f'{NAMES[n % 12]}{n // 12 - 1}'


def camel(s):
    c = re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)
    return '_' + c if c[0].isdigit() else c


def regions(pack, iid):
    t = open(os.path.join(PACKS, pack, 'instruments', iid + '.toml')).read()
    out = []
    for block in t.split('[[region]]')[1:]:
        if re.search(r'^trigger = "release"', block, re.M):
            continue
        root = re.search(r'^root = (\d+)', block, re.M)
        keys = re.search(r'^keys = \[(\d+), (\d+)\]', block, re.M)
        out.append((int(root.group(1)) if root else 60, (int(keys.group(1)), int(keys.group(2))) if keys else None))
    return out, t


def phrase(pack, iid):
    """The notes (pitch, start beat, length, velocity) and the phrase's length in beats."""
    rs, t = regions(pack, iid)
    tail = TAIL.get(iid, 6)
    if iid in KITS:
        keys = sorted({k[0] for _, k in rs if k})
        notes, b = [], 0.0
        for k in keys:
            for v in (0.3, 0.65, 1.0):
                notes.append((k, b, 0.5, v))
                b += 0.5
        return notes, b + tail
    roots = sorted({r for r, _ in rs})
    lo, hi = roots[0], roots[-1]
    scale = [0, 2, 4, 5, 7, 9, 11]
    pool = [n for n in range(lo, hi + 1) if n % 12 in scale]
    six = [pool[round(i * (len(pool) - 1) / 5)] for i in range(6)]
    notes = [(n, float(i), 0.9, v) for i, (n, v) in enumerate(zip(six, [0.25, 0.4, 0.55, 0.7, 0.85, 1.0]))]
    mid = pool[len(pool) // 2]
    mid -= mid % 12
    mid = max(lo, min(hi - 7, mid))
    notes += [(mid + d, 6.0, 1.8, 0.8) for d in (0, 4, 7)]
    notes.append((pool[len(pool) // 3], 8.0, 6.0, 0.7))
    return notes, 8 + 6 + tail


def main(pack, ids):
    song = os.path.join(WORK, 'songs', f'{pack}-demo')
    os.makedirs(os.path.join(song, 'data'), exist_ok=True)
    have = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(PACKS, pack, 'instruments')))
    ids = ids or have
    t, sections, imports, tracks, mix = 0.0, [], [], [], []
    for iid in ids:
        notes, length = phrase(pack, iid)
        clip = {"clips": [{"id": re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x'), "start": t, "length": length,
                           "notes": [{"pitch": note(n), "start": s, "length": l, "velocity": v} for n, s, l, v in notes]}]}
        os.makedirs(os.path.join(song, 'data', iid), exist_ok=True)
        json.dump(clip, open(os.path.join(song, 'data', iid, 'notes.json'), 'w'), indent=1)
        toml = regions(pack, iid)[1]
        sections.append(dict(id=iid, start=t * 60 / BPM, seconds=length * 60 / BPM, notes=notes,
                             pitched=iid not in KITS, chime=iid == 'tubular-bells',
                             releases='trigger = "release"' in toml or 'mode = "gate"' in toml))
        imports.append(camel(iid))
        tracks.append(f'const {camel(iid)}Track = track("{iid}", {{ name: "{iid}" }}, ({{ lane }}) => {camel(iid)}(lane.notes("notes")));')
        mix.append(f'      "{iid}": {camel(iid)}Track.out,')
        t += length
    with open(os.path.join(song, 'song.ts'), 'w') as f:
        f.write(f'''// A demo of @m2/{pack}: each instrument in turn (scratch, not for the repo).
import {{ song, track }} from "@m2/core";
import {{ mixer }} from "std/mix";
import {{ {', '.join(imports)} }} from "@m2/{pack}/instruments";

{chr(10).join(tracks)}

// No master limiter, so the peaks measured are the instruments' own.
export default song(() =>
  mixer({{
{chr(10).join(mix)}
  }}),
);
''')
    with open(os.path.join(song, 'music2.toml'), 'w') as f:
        f.write(f'''[project]
name = "{pack} demo"
format = 1
sample_rate = 48000

[dependencies]
"@m2/core" = "2"
std = "0.10"
"@m2/{pack}" = "0.1"
''')
    with open(os.path.join(song, 'data', 'arrangement.json'), 'w') as f:
        f.write(json.dumps({"tempo": [{"beat": 0, "bpm": BPM}], "meter": []}, indent=2) + '\n')
    json.dump(sections, open(os.path.join(song, 'sections.json'), 'w'), indent=1)
    print(f"{song}: {len(ids)} instruments, {t * 60 / BPM:.0f} s")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
