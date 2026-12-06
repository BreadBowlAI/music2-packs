"""Finish a recorded pack's folder: m2pkg.toml (dependencies as today's import writes them), LICENSE,
README.md (credits, every instrument with its layers and size, what the import couldn't keep).

    python -I pack.py <specs module>
"""
import json, os, re, shutil, sys, glob, importlib.util
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import load, WORK, PACKS, STAGE
from tags import fit

def deps_from_import():
    for p in sorted(glob.glob(os.path.join(WORK, 'imported', '*', 'm2pkg.toml'))):
        s = open(p).read()
        return s[s.index('[dependencies]'):].strip()
    raise SystemExit('no imported pack to copy the dependencies from')

def size_of(folder):
    disk = 0; dec = 0; n = 0
    for dp, _, fs in os.walk(folder):
        for f in fs:
            p = os.path.join(dp, f)
            disk += os.path.getsize(p)
            if f.endswith('.wav'):
                i = sf.info(p)
                dec += i.frames * i.channels * 4
                n += 1
    return disk, dec, n

def main(mod):
    name = mod.PACK
    dest = os.path.join(PACKS, name)
    meta = mod.META
    toml = f'''[package]
name = "@m2/{name}"
version = "0.1.0"
license = "CC0-1.0"
description = {json.dumps(meta['description'])}
authors = [{', '.join(json.dumps(a) for a in meta['authors'])}]
repository = "https://github.com/BreadBowlAI/music2"
tags = [{', '.join(json.dumps(t) for t in fit(meta['tags']))}]

{deps_from_import()}
'''
    open(os.path.join(dest, 'm2pkg.toml'), 'w').write(toml)
    shutil.copy(meta.get('licence_file', os.path.join(WORK, 'src', 'vcsl-LICENSE')), os.path.join(dest, 'LICENSE'))
    present = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(dest, 'instruments'))}
    rows = []
    notes = []
    tot_disk = tot_dec = 0
    for sp in mod.INSTRUMENTS:
        iid = sp['id']
        if iid not in present:
            continue
        st = json.load(open(os.path.join(STAGE, iid, 'stats.json')))
        t0 = open(os.path.join(dest, 'instruments', iid + '.toml')).read()
        used = sorted(set(re.findall(r'^file = "(.*)"$', t0, re.M)))
        disk = sum(os.path.getsize(os.path.join(dest, f)) for f in used)
        dec = sum(sf.info(os.path.join(dest, f)).frames * sf.info(os.path.join(dest, f)).channels * 4 for f in used)
        n = len(used)
        tot_disk += disk; tot_dec += dec
        t = open(os.path.join(dest, 'instruments', iid + '.toml')).read()
        keys = [list(map(int, re.findall(r'-?\d+', k))) for k in re.findall(r'^keys = (\[.*\])', t, re.M)]
        lo = min(k[0] for k in keys) if keys else None
        hi = max(k[1] for k in keys) if keys else None
        held = 'held (loops)' if st['loops'] else ('rings out' if sp.get('oneshot') else 'fades')
        rows.append(f"| {sp['label']} | `{iid}` | {sp['source']} | {st['layers']} | {st['rr']} | "
                    f"{note(lo)}–{note(hi)} | {held} | {n} | {disk / 1e6:.1f} MB | {dec / 1e6:.0f} MB |")
        for l in st.get('import', []):
            notes.append(f"- {sp['label']}: {l}")
        for l in sp.get('left_out', []):
            notes.append(f"- {sp['label']}: {l}")
    camel = lambda s: re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)
    first = [sp for sp in mod.INSTRUMENTS if sp['id'] in present][0]['id']
    readme = f'''# {meta['title']}

**In short:** {meta['in_short']}

In a song: `import {{ {camel(first)} }} from "@m2/{name}/instruments";` (each instrument is named by its id
in camelCase).

## Instruments

| Instrument | Id | Recorded from | Velocity layers | Takes (round robin) | Keys | A held note | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}
| **All** | | | | | | | | **{tot_disk / 1e6:.0f} MB** | **{tot_dec / 1e6:.0f} MB** |

"In memory" is what music2 holds while a song plays the instrument: every recording decoded whole, as 32-bit
numbers (gaps #22).

{meta['body']}

## Credits

{meta['credits']}

Licence: CC0-1.0 (public domain), in `LICENSE`.

## What was left out, and why

{chr(10).join('- ' + l for l in meta.get('left_out', [])) or '- nothing'}

## What the import and the Sampler couldn't keep

{chr(10).join(notes) if notes else '- nothing'}
'''
    open(os.path.join(dest, 'README.md'), 'w').write(readme)
    print(f"{name}: {len(rows)} instruments, {tot_disk / 1e6:.0f} MB on disk, {tot_dec / 1e6:.0f} MB decoded")

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def note(n):
    if n is None:
        return '?'
    return f"{NAMES[n % 12]}{n // 12 - 1}"

if __name__ == '__main__':
    main(load(sys.argv[1]))
