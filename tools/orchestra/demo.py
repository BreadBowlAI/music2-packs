"""Write a demo song for a pack: every instrument plays a short phrase in its own 6 bars.

  demo.py <stage> <pack> <song folder>

Each slot (24 beats at 120 bpm, 12 s): a line of 8 notes low to high, soft to loud; the same note at four velocities
(one in each layer, so every layer plays); a held note (3 s, past every loop's end) let go; a chord. The kit: each
key at a velocity in each of its layers. Writes plan.json beside the song: every note and its slot, for measuring.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import defs  # noqa: E402

SLOT = 28  # beats
BPM = 120


def camel(i):
    p = i.split("-")
    return p[0] + "".join(w[:1].upper() + w[1:] for w in p[1:])


def layer_vels(nl):
    """A velocity (0 to 1) in the middle of each of `nl` layers, as build.vel_bounds splits 1 to 127."""
    out = []
    for i in range(nl):
        lo, hi = (i * 127) // nl + 1, ((i + 1) * 127) // nl
        out.append(round(((lo + hi) / 2) / 127, 3))
    return out


def phrase(inst, rep):
    if inst["kind"] == "kit":
        notes, t = [], 0.0
        for key, name, *_ in defs.KIT:
            ss = [s for s in rep["recordings"] if s.get("group") == key]
            nl = len({s["layer"] for s in ss})
            for v in layer_vels(nl):
                notes.append(dict(pitch=key, start=t, length=0.5, velocity=v, what="layer"))
                t += 0.5
            t += 0.5
        return notes, t
    roots = sorted({s["root"] for s in rep["recordings"] if s.get("out")})
    lo, hi = roots[0], roots[-1]
    line = [round(lo + (hi - lo) * i / 7) for i in range(8)]
    vel_line = [round(0.15 + 0.85 * i / 7, 3) for i in range(8)]
    nl = len({s["L"] for s in rep["recordings"] if s.get("out")})
    mid = roots[len(roots) // 2]
    notes = []
    for i, (p, v) in enumerate(zip(line, vel_line)):
        notes.append(dict(pitch=p, start=i * 0.75, length=0.7, velocity=v, what="line"))
    for i, v in enumerate(layer_vels(nl) if nl > 1 else [0.3, 0.6, 0.9]):
        notes.append(dict(pitch=mid, start=7 + i, length=0.9, velocity=v, what="layer"))
    t = 7 + max(nl, 3) + 1
    held = mid + 1  # a semitone off its recording: the loop played transposed
    notes.append(dict(pitch=held, start=t, length=6.0, velocity=0.63, what="held"))
    t += 7
    if inst["pitch"] == "timpani":
        chord = [lo + 5, hi - 2]
    else:
        base = min(max(mid - 4, lo), hi - 7)
        chord = [base, base + 4, base + 7]
    for p in chord:
        notes.append(dict(pitch=p, start=t, length=3.0, velocity=0.8, what="chord"))
    return notes, t + 3


def main():
    stage, pack, out = sys.argv[1:4]
    insts = [i for i in defs.INSTRUMENTS if i["pack"] == pack and not i.get("left_out")]
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    tracks, mix, plan, t0 = [], [], [], 0.0
    for inst in insts:
        rep = json.load(open(os.path.join(stage, pack, inst["id"], inst["id"] + ".json")))
        notes, length = phrase(inst, rep)
        slot = max(SLOT, int(-(-(length + 4) // 4)) * 4)
        d = os.path.join(out, "data", inst["id"])
        os.makedirs(d, exist_ok=True)
        clip = {"clips": [{"start": t0, "length": slot, "notes": [
            {"pitch": n["pitch"], "start": n["start"], "length": n["length"], "velocity": n["velocity"]} for n in notes]}]}
        with open(os.path.join(d, "notes.json"), "w") as f:
            json.dump(clip, f, indent=1)
        tracks.append(f'const {camel(inst["id"])}Track = track("{inst["id"]}", {{ name: "{inst["label"]}" }}, '
                      f'({{ lane }}) => {camel(inst["id"])}(lane.notes("notes")));')
        mix.append(f'    "{inst["id"]}": {camel(inst["id"])}Track.out,')
        plan.append(dict(id=inst["id"], label=inst["label"], kind=inst["kind"], start_beat=t0, beats=slot,
                         start_s=t0 * 60 / BPM, seconds=slot * 60 / BPM, bars=[int(t0 // 4) + 1, int((t0 + slot) // 4)],
                         notes=notes))
        t0 += slot
    names = ", ".join(camel(i["id"]) for i in insts)
    code = (f'// A demo of @m2/{pack}: each instrument plays a short phrase in its own bars.\n\n'
            'import { song, track } from "@m2/core";\n'
            'import { mixer } from "std/mix";\n'
            f'import {{ {names} }} from "@m2/{pack}/instruments";\n\n'
            + "\n".join(tracks) + "\n\nexport default song(() =>\n  mixer({\n" + "\n".join(mix) + "\n  }),\n);\n")
    with open(os.path.join(out, "song.ts"), "w") as f:
        f.write(code)
    with open(os.path.join(out, "music2.toml"), "w") as f:
        f.write(f'[project]\nname = "{pack}-demo"\nformat = 1\nsample_rate = 48000\n\n[dependencies]\n'
                f'"@m2/core" = "2"\nstd = "0.10"\n"@m2/{pack}" = "0.1"\n')
    with open(os.path.join(out, "data", "arrangement.json"), "w") as f:
        f.write('{\n  "tempo": [\n    {"beat": 0, "bpm": 120}\n  ],\n  "meter": []\n}\n')
    with open(os.path.normpath(out) + ".plan.json", "w") as f:
        json.dump(plan, f, indent=1)
    print(f"{pack}: {len(insts)} instruments, {t0 * 60 / BPM:.0f} s")


if __name__ == "__main__":
    main()
