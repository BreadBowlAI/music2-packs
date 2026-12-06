"""Finish a recorded pack's folder: m2pkg.toml, LICENSE, README.md (what it is, every instrument with its notes,
layers, takes and size, the credits for every source, what was left out and what the import couldn't keep).

    python -I pack2.py <specs module>
"""
import json, os, re, shutil, sys
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rec import load, STAGE, PACKS, IMPORTED, nname
from tags import fit

def deps_from_import(dest=None):
    # what today's import writes; once the import copies are gone, what the pack already says
    if dest and not os.path.isdir(IMPORTED) and os.path.exists(os.path.join(dest, 'm2pkg.toml')):
        s = open(os.path.join(dest, 'm2pkg.toml')).read()
        return s[s.index('[dependencies]'):].strip()
    for d in sorted(os.listdir(IMPORTED)):
        p = os.path.join(IMPORTED, d, 'm2pkg.toml')
        if os.path.exists(p):
            s = open(p).read()
            return s[s.index('[dependencies]'):].strip()
    raise SystemExit('no imported pack to copy the dependencies from')

def files_of(toml):
    return sorted(set(re.findall(r'^file = "(.*)"$', toml, re.M)))

def main(mod):
    name = mod.PACK
    dest = os.path.join(PACKS, name)
    meta = mod.META
    toml = f'''[package]
name = "@m2/{name}"
version = "0.1.0"
license = {json.dumps(meta.get('license', 'CC0-1.0'))}
description = {json.dumps(meta['description'])}
authors = [{', '.join(json.dumps(a) for a in meta['authors'])}]
repository = "https://github.com/BreadBowlAI/music2"
tags = [{', '.join(json.dumps(t) for t in fit(meta['tags']))}]

{deps_from_import(dest)}
'''
    open(os.path.join(dest, 'm2pkg.toml'), 'w').write(toml)
    shutil.copy(meta['licence_file'], os.path.join(dest, 'LICENSE'))
    present = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(dest, 'instruments'))}
    rows, notes, credits = [], [], []
    seen_files = set()
    tot_disk = tot_dec = 0
    for sp in mod.INSTRUMENTS:
        iid = sp['id']
        if iid not in present:
            continue
        st = json.load(open(os.path.join(STAGE, iid, 'stats.json')))
        t = open(os.path.join(dest, 'instruments', iid + '.toml')).read()
        used = files_of(t)
        disk = sum(os.path.getsize(os.path.join(dest, f)) for f in used)
        dec = sum(sf.info(os.path.join(dest, f)).frames * sf.info(os.path.join(dest, f)).channels * 4 for f in used)
        new = [f for f in used if f not in seen_files]
        tot_disk += sum(os.path.getsize(os.path.join(dest, f)) for f in new)
        tot_dec += sum(sf.info(os.path.join(dest, f)).frames * sf.info(os.path.join(dest, f)).channels * 4 for f in new)
        seen_files.update(used)
        shared = '' if len(new) == len(used) else f" (the {sp.get('shares', 'same')} recordings)"
        rows.append(f"| {sp['label']} | `{iid}` | {sp['source']} | {nname(st['lo'])}–{nname(st['hi'])} ({st['notes']} recorded) | "
                    f"{st['layers']} | {st['rr']} | {'yes' if st.get('releases') else 'no'} | {len(used)}{shared} | "
                    f"{disk / 1e6:.1f} MB | {dec / 1e6:.0f} MB |")
        for l in st.get('import', []):
            notes.append(f"- {sp['label']}: {l}")
        if sp['credit'] not in credits:
            credits.append(sp['credit'])
    for c in meta.get('extra_credits', []):
        if c not in credits:
            credits.append(c)
    camel = lambda s: re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), s)
    camel_id = lambda s: ('_' + camel(s)) if s[0].isdigit() else camel(s)
    first = [sp for sp in mod.INSTRUMENTS if sp['id'] in present][0]['id']
    readme = f'''# {meta['title']}

**In short:** {meta['in_short']}

In a song: `import {{ {camel_id(first)} }} from "@m2/{name}/instruments";` (each instrument is named by its id
in camelCase{', and `_12StringGuitar` for the 12-string, as a name in code can\'t start with a digit' if any(sp['id'][0].isdigit() for sp in mod.INSTRUMENTS if sp['id'] in present) else ''}).

## Instruments

| Instrument | Id | Recorded from | Notes | Velocity layers | Takes (round robin) | Release sounds | Recordings | On disk | In memory |
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}
| **All** | | | | | | | | **{tot_disk / 1e6:.0f} MB** | **{tot_dec / 1e6:.0f} MB** |

"Notes" is the keys an instrument plays, and how many notes were recorded: the rest play the nearest recording,
higher or lower. "In memory" is what music2 holds while a song plays the instrument: every recording decoded whole,
as 32-bit numbers (gaps #22). The total counts a recording two instruments share once.

{meta['body']}

## Credits

{chr(10).join('- ' + c for c in credits)}

Licence: {meta.get('license_words', 'CC0-1.0 (public domain): every recording here is CC0, in `LICENSE`. No credit is required; it is given anyway.')}

## What was left out, and why

{chr(10).join('- ' + l for l in meta.get('left_out', [])) or '- nothing'}

## What the import and the Sampler couldn't keep

{chr(10).join(notes) if notes else '- nothing'}
'''
    open(os.path.join(dest, 'README.md'), 'w').write(readme)
    print(f"{name}: {len(rows)} instruments, {tot_disk / 1e6:.0f} MB on disk, {tot_dec / 1e6:.0f} MB decoded")

if __name__ == '__main__':
    main(load(sys.argv[1]))
