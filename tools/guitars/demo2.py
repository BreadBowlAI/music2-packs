"""A scratch demo song that plays every instrument of a pack, one after another: six notes low to high and soft
to hard, a chord at velocity 0.8, for the guitars a strummed chord (its notes 15 to 25 ms apart, low to high),
and a held note let go, with room for its tail. Writes songs/<pack>-demo and its sections.json (where each
instrument plays, in seconds, for analyse.py).

    python -I demo2.py <specs module>
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rec import load, PACKS, WORK, nname

BPM = 120
GAPS_MS = [18, 22, 16, 24, 20, 17, 23]  # a hand's strum isn't even

def camel(s):
    c = re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)
    return '_' + c if c[0].isdigit() else c

def roots(iid, pack):
    t = open(os.path.join(PACKS, pack, 'instruments', iid + '.toml')).read()
    out = set()
    for block in t.split('[[region]]')[1:]:
        if re.search(r'^trigger = "release"', block, re.M):
            continue
        out.add(int(re.search(r'^root = (\d+)', block, re.M).group(1)))
    return sorted(out)

def phrase(sp):
    """(pitch, start beat, length in beats, velocity) and the phrase's length in beats."""
    rs = roots(sp['id'], sp['pack'])
    d = sp.get('demo', {})
    lo, hi = d.get('range', (rs[0], rs[-1]))
    scale = [0, 2, 4, 5, 7, 9, 11]
    pool = [n for n in range(lo, hi + 1) if n % 12 in scale]
    six = [pool[round(i * (len(pool) - 1) / 5)] for i in range(6)]
    notes = []
    for i, (n, v) in enumerate(zip(six, [0.25, 0.4, 0.55, 0.7, 0.85, 1.0])):
        notes.append((n, float(i), 0.9, v))
    b = 6.0
    chord = d.get('chord')
    if not chord:
        mid = pool[len(pool) // 2]
        mid -= mid % 12
        mid = max(lo, min(hi - 7, mid))
        chord = [mid, mid + 4, mid + 7]
    for n in chord:
        notes.append((n, b, 1.8, 0.8))
    b += 2.0
    if d.get('strum'):
        t = 0.0
        for i, n in enumerate(d['strum']):
            notes.append((n, b + t, 1.8 - t, 0.8))
            t += GAPS_MS[i % len(GAPS_MS)] / 1000 * BPM / 60
        b += 2.0
    held = d.get('held', pool[len(pool) // 3])
    notes.append((held, b, 6.0, 0.7))
    b += 6.0
    return notes, b + d.get('tail_beats', 6)

def main(mod, out=None):
    pack = mod.PACK
    song = out or os.path.join(WORK, 'songs', f'{pack}-demo')
    if os.path.isdir(os.path.join(song, 'data')):
        import shutil
        shutil.rmtree(os.path.join(song, 'data'))
    os.makedirs(os.path.join(song, 'data'), exist_ok=True)
    present = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(PACKS, pack, 'instruments'))}
    only = os.environ.get('ONLY')
    sps = [sp for sp in mod.INSTRUMENTS if sp['id'] in present and (not only or sp['id'] in only.split(','))]
    t = 0.0
    sections, imports, tracks, mix = [], [], [], []
    for sp in sps:
        iid = sp['id']
        notes, length = phrase(sp)
        cid = re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x')
        clip = {"clips": [{"id": cid, "start": t, "length": length,
                           "notes": [{"pitch": nname(n), "start": round(s, 6), "length": round(l, 6), "velocity": v} for n, s, l, v in notes]}]}
        os.makedirs(os.path.join(song, 'data', iid), exist_ok=True)
        json.dump(clip, open(os.path.join(song, 'data', iid, 'notes.json'), 'w'), indent=1)
        toml = open(os.path.join(PACKS, sp['pack'], 'instruments', iid + '.toml')).read()
        sections.append(dict(id=iid, start=t * 60 / BPM, seconds=length * 60 / BPM, notes=notes,
                             releases='trigger = "release"' in toml, pitched=True))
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
