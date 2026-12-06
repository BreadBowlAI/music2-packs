"""A scratch demo song that plays every instrument of a pack, one after another: notes low to high,
soft to loud, a chord, a held note let go, and room for its tail. Writes songs/<pack>-demo and
sections.json (where each instrument plays, in seconds).

    python -I demo.py <specs module>
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import load, WORK, PACKS
from pack import note

BPM = 120

def camel(s):
    c = re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)
    return '_' + c if c[0].isdigit() else c

def regions(iid, pack):
    t = open(os.path.join(PACKS, pack, 'instruments', iid + '.toml')).read()
    out = []
    for block in t.split('[[region]]')[1:]:
        root = re.search(r'^root = (\d+)', block, re.M)
        keys = re.search(r'^keys = \[(\d+), (\d+)\]', block, re.M)
        trig = re.search(r'^trigger = "(\w+)"', block, re.M)
        if trig and trig.group(1) == 'release':
            continue
        out.append((int(root.group(1)) if root else 60, (int(keys.group(1)), int(keys.group(2))) if keys else None))
    return out

def phrase(sp):
    """The notes (pitch, start beat, length, velocity) and the phrase's length in beats."""
    if sp.get('demo'):
        return sp['demo']()
    rs = regions(sp['id'], sp['pack'])
    roots = sorted(set(r for r, _ in rs))
    if sp.get('fixed_keys') or not sp.get('pitched', True):
        keys = sorted(set(k[0] for _, k in rs if k))
        notes = []
        b = 0.0
        for k in keys:
            for v in (0.3, 0.65, 1.0):
                notes.append((k, b, 0.5, v)); b += 0.5
        return notes, b + sp.get('tail_beats', 6)
    lo, hi = roots[0], roots[-1]
    if hi - lo < 7:
        # one recorded note (a drone): held at its own note, softer and louder, and a tone lower
        return [(lo, 0.0, 4.0, 0.5), (lo, 4.5, 4.0, 1.0), (lo - 2, 9.0, 4.0, 0.8)], 13 + sp.get('tail_beats', 6)
    scale = [0, 2, 4, 5, 7, 9, 11]
    pool = [n for n in range(lo, hi + 1) if n % 12 in scale]
    six = [pool[round(i * (len(pool) - 1) / 5)] for i in range(6)]
    notes = []
    vels = [0.25, 0.4, 0.55, 0.7, 0.85, 1.0]
    for i, (n, v) in enumerate(zip(six, vels)):
        notes.append((n, float(i), 0.9, v))
    mid = pool[len(pool) // 2]
    mid -= mid % 12
    mid = max(lo, min(hi - 7, mid))
    for d in (0, 4, 7):
        notes.append((mid + d, 6.0, 1.8, 0.8))
    held = pool[len(pool) // 3]
    notes.append((held, 8.0, 6.0, 0.7))
    return notes, 8 + 6 + sp.get('tail_beats', 6)

def main(mod, out=None):
    pack = mod.PACK
    song = out or os.path.join(WORK, 'songs', f'{pack}-demo')
    os.makedirs(os.path.join(song, 'data'), exist_ok=True)
    present = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(PACKS, pack, 'instruments'))}
    sps = [sp for sp in mod.INSTRUMENTS if sp['id'] in present]
    t = 0.0
    sections = []
    imports, tracks, mix = [], [], []
    for sp in sps:
        iid = sp['id']
        notes, length = phrase(sp)
        clip = {"clips": [{"id": re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x'), "start": t,
                           "length": length,
                           "notes": [{"pitch": note(n), "start": s, "length": l, "velocity": v}
                                     for n, s, l, v in notes]}]}
        os.makedirs(os.path.join(song, 'data', iid), exist_ok=True)
        json.dump(clip, open(os.path.join(song, 'data', iid, 'notes.json'), 'w'), indent=1)
        sections.append(dict(id=iid, start=t * 60 / BPM, seconds=length * 60 / BPM, notes=notes,
                             harmonics=sp.get('harmonics'), releases='trigger = "release"' in open(os.path.join(PACKS, sp['pack'], 'instruments', iid + '.toml')).read(), pitched=sp.get('pitched', True) and not sp.get('fixed_keys')))
        imports.append(camel(iid))
        tracks.append(f'const {camel(iid)}Track = track("{iid}", {{ name: "{sp["label"]}" }}, ({{ lane }}) => {camel(iid)}(lane.notes("notes")));')
        mix.append(f'      "{iid}": {camel(iid)}Track.out,')
        t += length
    open(os.path.join(song, 'song.ts'), 'w').write(f'''// A demo of {pack}: each instrument in turn (scratch, not for the repo).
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
    open(os.path.join(song, 'music2.toml'), 'w').write(f'''[project]
name = "{pack} demo"
format = 1
sample_rate = 48000

[dependencies]
"@m2/core" = "2"
std = "0.10"
"@m2/{pack}" = "0.1"
''')
    open(os.path.join(song, 'data', 'arrangement.json'), 'w').write(
        json.dumps({"tempo": [{"beat": 0, "bpm": BPM}], "meter": []}, indent=2) + '\n')
    json.dump(sections, open(os.path.join(song, 'sections.json'), 'w'), indent=1)
    print(f"{song}: {len(sps)} instruments, {t * 60 / BPM:.0f} s")

if __name__ == '__main__':
    main(load(sys.argv[1]))
