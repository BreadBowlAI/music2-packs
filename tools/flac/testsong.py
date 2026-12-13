# Writes a song that plays every instrument of a pack, one after another, at 120 BPM:
#  - a phrase: its lowest, middle and highest notes, each soft (0.2) then loud (0.95), a chord at 0.8, a note held 4 s;
#  - then a sweep: every region group (its keys and its velocities) once for each of its takes, so every
#    recording of the pack is played at least once (a release sound plays as its note lets go).
# python -I testsong.py <pack folder> <song folder> <pack name> <requirement>
import json, os, sys, tomllib

pack, out, name, req = sys.argv[1:5]
if os.path.exists(out):
    sys.exit(f"{out} is there already")
os.makedirs(f"{out}/tracks"); os.makedirs(f"{out}/data")

def camel(s):
    a = s.split("-")
    return a[0] + "".join(w.capitalize() for w in a[1:])

tracks = []
t0 = 0.0
played = set(); files = set()
for fn in sorted(os.listdir(f"{pack}/instruments")):
    if not fn.endswith(".toml"):
        continue
    key = fn[:-5]
    inst = tomllib.load(open(f"{pack}/instruments/{fn}", "rb"))
    regs = inst["region"]
    files |= {r["file"] for r in regs}
    on = [r for r in regs if r.get("trigger") != "release"]
    lo = min(r["keys"][0] for r in on); hi = max(r["keys"][1] for r in on); mid = (lo + hi) // 2
    notes = []
    def n(p, s, l, v):
        notes.append({"pitch": p, "start": round(t0 + s, 4), "length": l, "velocity": v})
    for i, p in enumerate((lo, mid, hi)):
        n(p, 2 * i, 1, 0.2); n(p, 2 * i + 1, 1, 0.95)
    for p in sorted({mid, min(mid + 4, hi), min(mid + 7, hi), min(mid + 12, hi)}):
        n(p, 6, 2, 0.8)
    n(max(lo, mid - 5), 8.5, 8, 0.6)
    # The sweep: groups of regions a note on (not a release) chooses among.
    groups = {}
    for r in regs:
        if r.get("trigger") == "release":
            continue
        vel = tuple(r.get("velocity", [1, 127]))
        g = groups.setdefault((tuple(r["keys"]), vel), {"takes": set(), "root": r["root"]})
        g["takes"].add(tuple(r.get("round_robin", [1, 1])))
    t = 17.0
    for (keys, vel), g in sorted(groups.items()):
        p = g["root"] if keys[0] <= g["root"] <= keys[1] else keys[0]
        v = round((vel[0] + vel[1]) / 2 / 127, 4)
        for _ in g["takes"]:
            n(p, t, 0.4, v); t += 0.5
            played.add((key, keys, vel))
    length = t + 4
    os.makedirs(f"{out}/data/{key}")
    with open(f"{out}/data/{key}/notes.json", "w") as f:
        json.dump({"clips": [{"id": f"{key}1", "start": 0, "length": round(t0 + length, 4), "notes": notes}]}, f, indent=1)
    with open(f"{out}/tracks/{key}.ts", "w") as f:
        f.write(f'import {{ track }} from "@m2/core";\nimport {{ {camel(key)} }} from "{name}/instruments";\n\n'
                f'export default track("{key}", {{ name: "{inst["label"]}" }}, ({{ lane }}) => {camel(key)}(lane.notes("notes")));\n')
    tracks.append(key)
    print(f"{key}: keys {lo}-{hi}, {len(notes)} notes, {len(groups)} groups, from beat {t0} to {t0 + length}")
    t0 += length + 4

imports = "".join(f'import {camel(k)}T from "./tracks/{k}";\n' for k in tracks)
chans = "".join(f'    "{k}": {{ in: {camel(k)}T.out, db: db(-6) }},\n' for k in tracks)  # -6 dB: no sample clips
with open(f"{out}/song.ts", "w") as f:
    f.write(f'// Plays every instrument of {name}, each on its own, then every recording: the same-bits test.\n'
            f'import {{ db, song }} from "@m2/core";\nimport {{ mixer }} from "std/mix";\n{imports}\n'
            f'export default song(() =>\n  mixer({{\n{chans}  }}),\n);\n')
with open(f"{out}/music2.toml", "w") as f:
    f.write(f'[project]\nname = "{name} same bits"\nformat = 1\nsample_rate = 48000\n\n'
            f'[dependencies]\n"@m2/core" = "2"\nstd = "0.10"\n"{name}" = "{req}"\n')
with open(f"{out}/data/arrangement.json", "w") as f:
    f.write('{\n  "tempo": [\n    {"beat": 0, "bpm": 120}\n  ],\n  "meter": []\n}\n')
print(f"{len(tracks)} tracks, {len(files)} recordings, {t0 / 2:.0f} s")
