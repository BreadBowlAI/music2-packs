"""Write a small music2 song from a JSON spec:
{"name": ..., "bpm": 60, "tracks": [{"id": "piano", "name": "Grand Piano", "pack": "@m2/grand-piano",
  "version": "0.2", "fn": "grandPiano", "notes": [[pitch, start_beat, length_beats, velocity], ...]}],
 "master": null | {"ceiling": -1.0}, "fx": "<ts expression using x>"}
python -I mksong.py spec.json <song folder>"""
import json, os, shutil, sys

spec = json.load(open(sys.argv[1]))
out = sys.argv[2]
shutil.rmtree(out, ignore_errors=True)
os.makedirs(os.path.join(out, 'data'))
deps = {}
for t in spec['tracks']:
    deps[t['pack']] = t.get('version', '0.2')
toml = ['[project]', f'name = {json.dumps(spec["name"])}', 'format = 1', 'sample_rate = 48000', '',
        '[dependencies]', '"@m2/core" = "2"', 'std = "0.10"']
toml += [f'"{p}" = "{v}"' for p, v in deps.items()]
open(os.path.join(out, 'music2.toml'), 'w').write('\n'.join(toml) + '\n')
json.dump({"tempo": [{"beat": 0, "bpm": spec.get('bpm', 60)}], "meter": []},
          open(os.path.join(out, 'data', 'arrangement.json'), 'w'))
imports = {}
for t in spec['tracks']:
    imports.setdefault(t['pack'], set()).add(t['fn'])
lines = [f"// {spec['name']} (scratch, made by tools/mksong.py).", 'import { song, track } from "@m2/core";',
         'import { mixer } from "std/mix";']
if spec.get('master'):
    lines.append('import { master } from "std/mix";'.replace('{ master }', '{ master }'))
for p, fns in imports.items():
    lines.append(f'import {{ {", ".join(sorted(fns))} }} from "{p}/instruments";')
lines.append('')
for t in spec['tracks']:
    os.makedirs(os.path.join(out, 'data', t['id']))
    end = max((n[1] + n[2] for n in t['notes']), default=1) + 8
    clip = {"clips": [{"id": "c" + t['id'].replace('-', '')[:6], "start": 0.0, "length": float(end),
                       "notes": [{"pitch": int(n[0]), "start": round(float(n[1]), 4), "length": round(float(n[2]), 4),
                                  "velocity": round(float(n[3]), 4)} for n in t['notes']]}]}
    json.dump(clip, open(os.path.join(out, 'data', t['id'], 'notes.json'), 'w'))
    v = t['id'].replace('-', '_')
    lines.append(f'const {v} = track("{t["id"]}", {{ name: {json.dumps(t["name"])} }}, ({{ lane }}) => {t["fn"]}(lane.notes("notes")));')
lines.append('')
mix = ', '.join(f'"{t["id"]}": {t["id"].replace("-", "_")}.out' for t in spec['tracks'])
if spec.get('master'):
    lines.append(f'export default song(() => master(mixer({{ {mix} }}), {{ ceiling: {spec["master"]["ceiling"]} }}));')
else:
    lines.append('// No master limiter: the peaks measured are the instrument\'s own.')
    lines.append(f'export default song(() => mixer({{ {mix} }}));')
open(os.path.join(out, 'song.ts'), 'w').write('\n'.join(lines) + '\n')
print('wrote', out)
