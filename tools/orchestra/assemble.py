"""Make each pack from its staged instruments: import every SFZ with `m2 pack import-sfz`, then put the
instruments together in one pack folder with its manifest, README and LICENSE, build and check it.

  assemble.py <m2> <stage> <imports> <packs> <vsco LICENSE> [pack ...]
"""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402
import defs  # noqa: E402

PACK_TAGS = {
    "strings": ["strings", "orchestral", "cinematic", "classical", "acoustic"],
    "brass": ["brass", "orchestral", "cinematic", "classical", "acoustic"],
    "woodwinds": ["woodwind", "orchestral", "classical", "cinematic", "acoustic"],
    "orchestral-percussion": ["perc", "drums", "bells", "orchestral", "cinematic", "classical"],
}
DESC = {
    "strings": "Recorded orchestral strings: violin, viola and cello sections (sustain, short, pizzicato), a solo violin, a double bass and a harp, from VSCO 2 Community Edition",
    "brass": "Recorded orchestral brass: trumpet (sustain, short, muted), French horn, trombone and tuba (sustain, short), from VSCO 2 Community Edition",
    "woodwinds": "Recorded orchestral woodwinds: flute, piccolo, oboe, clarinet and bassoon (sustain, short), from VSCO 2 Community Edition",
    "orchestral-percussion": "Recorded orchestral percussion: timpani (hits and rolls), glockenspiel, xylophone, marimba, tubular bells and a kit of drums, cymbals, gong and triangle, from VSCO 2 Community Edition",
}


def camel(i):
    p = i.split("-")
    return p[0] + "".join(w[:1].upper() + w[1:] for w in p[1:])


def toml_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def run(cmd, log):
    r = subprocess.run(cmd, capture_output=True, text=True)
    with open(log, "w") as f:
        f.write(" ".join(cmd) + "\n" + r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit(f"failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout}{r.stderr}")
    return r.stdout + r.stderr


def edit_toml(text, inst, rep, sfz):
    vals = rep["values"]
    lines = text.split("\n")
    out = []
    for ln in lines:
        if ln.startswith("# Made by `m2 pack import-sfz`"):
            out.append(f"# Made by `m2 pack import-sfz` from {sfz}, which tools/build.py wrote from VSCO 2 CE's recordings")
            out.append("# (pitch measured and tuned, trimmed, looped, levels matched). Then by hand: description, tags,")
            out.append("# level (each instrument's mezzo-forte note made about as loud as the others'), voices.")
            continue
        if ln.startswith("description = "):
            out.append(f"description = {toml_str(inst['desc'])}")
            out.append("tags = [" + ", ".join(toml_str(t) for t in inst["tags"]) + "]")
            continue
        if ln.startswith("mode = "):
            out.append(ln)
            out.append(f"level = {vals['level']:g}")
            continue
        if ln.startswith("voices = "):
            out.append(f"voices = {vals['voices']}")
            continue
        out.append(ln)
    return "\n".join(out)


def layers_and_takes(rep):
    regs = rep.get("recordings", [])
    used = [s for s in regs if s.get("out")]
    if not used:
        return 0, 0
    nl = len({s.get("L", s.get("layer")) for s in used})
    by = {}
    for s in used:
        by.setdefault((s.get("root", s.get("group")), s.get("L", s.get("layer"))), 0)
        by[(s.get("root", s.get("group")), s.get("L", s.get("layer")))] += 1
    return nl, max(by.values())


def readme(pack, insts, reps, total_disk, total_dec):
    P = defs.PACKS[pack]
    name = f"@m2/{pack}"
    lines = [
        f"# {P['label']}",
        "",
        f"**In short:** {P['blurb']} Recorded instruments for music2, from VSCO 2 Community Edition (CC0: free for any use).",
        f"Each articulation is its own instrument (the Sampler has no key switches). {len(insts)} instruments, "
        f"{total_disk:.0f} MB on disk, about {total_dec:.0f} MB in memory when every one is open.",
        "",
        "In a song:",
        "",
        "```ts",
        f'import {{ {", ".join(camel(i["id"]) for i in insts[:2])} }} from "{name}/instruments";',
        "```",
        "",
        "## What's in it",
        "",
        "| Instrument | In code | Plays | Notes | Velocity layers | Takes (round robin) | Recordings | Size on disk | In memory | Mezzo-forte note |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for i, r in zip(insts, reps):
        nl, nt = layers_and_takes(r)
        plays = {"sustain": "held notes, looped", "short": "short notes, played whole", "ring": "struck or plucked, rings out",
                 "roll": "a roll, looped while held", "kit": "one sound a key"}[i["kind"]]
        rng = " to ".join(r["range"]) if r.get("range") else "see the key map"
        lines.append(f"| {i['label']} | `{camel(i['id'])}` | {plays} | {rng} | {nl} | {nt} | {r['files']} | "
                     f"{r['disk_mb']:.1f} MB | {r['decoded_mb']:.1f} MB | "
                     + (f"{r['mf_loudness']:.0f} LUFS |" if r.get("mf_loudness") is not None else "each sound about -20 LUFS |"))
    lines += [""]
    if pack == "orchestral-percussion":
        lines += ["## The kit's keys", "",
                  "Orchestral Percussion Kit puts one sound on each key, on General MIDI's drum keys where there is one "
                  "(C1 is MIDI note 36).", "",
                  "| Key | Note | Sound | Velocity layers | Takes |", "|---|---|---|---|---|"]
        kit = next(r for i, r in zip(insts, reps) if i["kind"] == "kit")
        for key, nm, rx, lrx, grp, off in defs.KIT:
            ss = [s for s in kit["recordings"] if s.get("group") == key]
            nl = len({s["layer"] for s in ss})
            nt = max(sum(1 for s in ss if s["layer"] == l) for l in {s["layer"] for s in ss})
            extra = " (a muted triangle stops the open one)" if off else ""
            lines.append(f"| {key} | {A.midi_name(key)} | {nm}{extra} | {nl} | {nt} |")
        lines.append("")
    lines += [
        "## How it was made",
        "",
        "- **From VSCO 2 CE's recordings**, by a script that reads each file's name (note, velocity layer, take) and writes "
        "an SFZ for each instrument, then `m2 pack import-sfz`, then the instruments put in one pack.",
        "- **Pitch:** every recording's pitch was measured (its harmonics; bars by their strongest partial; timpani by their "
        "principal mode) and set as its root note; a recording more than 5 cents off its note is tuned back with the region's "
        "`tune`. Each instrument plays where it sounds (the glockenspiel plays G5 to C8, as it sounds, not as it's written).",
        "- **Keys:** every note between two recordings is played by the nearest one (a tie goes to the higher one, played "
        "down), and each end goes 2 notes past the last recording.",
        "- **Held notes:** a loop was found in each held recording (both ends where the sound matches in shape and level, "
        "away from accents) and a crossfade written into the file before the loop's end, so it holds as long as the key "
        "does, with no click at the seam. When the key is let go it fades over the instrument's release (strings 0.4 s, "
        "solo violin 0.3 s, double bass 0.5 s, brass 0.2 to 0.25 s, woodwinds 0.2 s).",
        "- **Short and struck notes** play whole whatever the note's length (oneshot), trimmed where their room sound "
        "has faded.",
        "- **Files:** 16-bit WAV at 44.1 kHz (the recordings' own rate), stereo; each trimmed of the silence before it "
        "(the attack kept whole) and faded at its end, then made as loud as 16 bits allow, its region's `volume` "
        "giving its level back.",
        "- **Levels:** a mezzo-forte note (velocity 80) of every instrument is about as loud, about -20 LUFS on its own "
        "(the level each instrument's `level` sets: the table's last column). Some are quieter on purpose: a note "
        "at full velocity must stay under -2 dBFS and a three-note chord at velocity 0.8 must not clip, and loud "
        "brass, timpani and some short notes have sharp peaks, so they sit 2 to 12 dB lower: turn their `level` up "
        "if they are too quiet in a mix. Each note is moved halfway to its layer's average loudness (at most 6 dB), "
        "so a melody across the range stays even. Velocity layers keep 3 to 6 dB apart; within a layer velocity "
        "changes the level too.",
        "",
        "## Credits",
        "",
        "Recordings: **VS Chamber Orchestra: Community Edition (VSCO 2 CE)** by **Versilian Studios**: recorded by "
        "**Sam Gossner** and Simon Dalzell, sample cutting by Elan Hickler / Soundemote. "
        "<https://github.com/sgossner/VSCO-2-CE>, <http://vis.versilstudios.net/vsco-community.html>. "
        "Released under CC0 1.0 (in `LICENSE`): anyone may use them for anything. Thank you, Versilian Studios.",
        "",
        "Prepared for music2 (looped, tuned, levelled) by music2's contributors; this pack is CC0 1.0 too.",
        "",
    ]
    left = [i for i in defs.INSTRUMENTS if i["pack"] == pack and i.get("left_out")]
    lines += ["## What it leaves out", ""]
    for i in left:
        lines.append(f"- **{i['label']}**: {i['left_out']}.")
    for note in NOTES.get(pack, []):
        lines.append(f"- {note}")
    lines += [""]
    return "\n".join(lines)


NOTES = {
    "strings": [
        "These six are left out to keep the pack under 300 MB in memory (the Sampler holds every recording whole, "
        "gap #22). VSCO 2 CE has them; a later version can add them once recordings stream from the disk.",
        "The pizzicato instruments play one take a note (VSCO has two): memory again. The short notes keep both takes.",
        "No legato between notes, no crossfade between velocity layers, no key switches (gap #22).",
    ],
    "brass": [
        "French horn: VSCO 2 CE has no horn recordings between C4 and D5, so those notes are C4 or D5 played up to 7 "
        "notes away.",
        "Trumpet with vibrato, the Harmon mute, the French horn's mute and the trombone with vibrato: rarer, left out.",
        "VSCO 2 CE's second, older trombone set (Old Trombone): the tenor trombone covers it.",
        "No legato, no crossfade between velocity layers, no key switches (gap #22).",
    ],
    "woodwinds": [
        "Flute (sustain): its soft layer is the straight (no vibrato) recording and its loud layer the vibrato one: "
        "VSCO 2 CE has one vibrato layer.",
        "Piccolo: VSCO 2 CE has 5 notes of it, so each recording plays up to 4 notes away.",
        "Flute (short): VSCO 2 CE's staccato flute starts at A4, so it plays from G4 (the sustained flute from A#3).",
        "Clarinet: VSCO 2 CE's recordings named F#5 sound F (measured), so they play as F; F# is the F or G next to it.",
        "No saxophones or recorders: VSCO 2 CE has none.",
        "Oboe straight (no vibrato), bassoon with vibrato and the flute's expressive vibrato: left out, the ones kept "
        "are the usual sound.",
        "No legato, no crossfade between velocity layers, no key switches (gap #22).",
    ],
    "orchestral-percussion": [
        "Vibraphone: VSCO 2 CE has one note of it (`@m2/mallets` models one).",
        "Congas, bongos and other Latin drums, the alien and zap effects, the bowed cymbal: not orchestral, left out.",
        "Tubular bells: 4 recordings (C4, G4, C5, F5) cover C4 to G5.",
    ],
}


def main():
    m2, stage, imports, packs, lic = sys.argv[1:6]
    which = sys.argv[6:] or list(defs.PACKS)
    os.makedirs(imports, exist_ok=True)
    for pack in which:
        insts = [i for i in defs.INSTRUMENTS if i["pack"] == pack and not i.get("left_out")]
        dest = os.path.join(packs, pack)
        if os.path.exists(dest):
            shutil.rmtree(dest)
        os.makedirs(os.path.join(dest, "instruments"))
        os.makedirs(os.path.join(dest, "samples"))
        reps = []
        import_notes = {}
        total_disk = total_dec = 0.0
        for inst in insts:
            sd = os.path.join(stage, pack, inst["id"])
            rep = json.load(open(os.path.join(sd, inst["id"] + ".json")))
            reps.append(rep)
            total_disk += rep["disk_mb"]
            total_dec += rep["decoded_mb"]
            imp = os.path.join(imports, inst["id"])
            if os.path.exists(imp):
                shutil.rmtree(imp)
            out = run([m2, "pack", "import-sfz", os.path.join(sd, inst["id"] + ".sfz"), imp, "--name", f"@m2/{inst['id']}",
                       "--label", inst["label"], "--category", defs.PACKS[pack]["category"], "--license", "CC0-1.0"],
                      os.path.join(imports, inst["id"] + ".log"))
            import_notes[inst["id"]] = [ln for ln in out.splitlines() if ln.startswith(("changed:", "left out:"))]
            tom = open(os.path.join(imp, "instruments", inst["id"] + ".toml")).read()
            with open(os.path.join(dest, "instruments", inst["id"] + ".toml"), "w") as f:
                f.write(edit_toml(tom, inst, rep, inst["id"] + ".sfz"))
            shutil.copytree(os.path.join(imp, "samples", inst["id"]), os.path.join(dest, "samples", inst["id"]))
            deps = open(os.path.join(imp, "m2pkg.toml")).read().split("[dependencies]")[1]
        with open(os.path.join(dest, "m2pkg.toml"), "w") as f:
            f.write("[package]\n")
            f.write(f'name = "@m2/{pack}"\nversion = "0.1.0"\nlicense = "CC0-1.0"\n')
            f.write(f"description = {toml_str(DESC[pack])}\n")
            f.write('authors = ["Versilian Studios (recordings)", "music2"]\n')
            f.write('repository = "https://github.com/BreadBowlAI/music2"\n')
            f.write("tags = [" + ", ".join(toml_str(t) for t in PACK_TAGS[pack]) + "]\n\n")
            f.write("[dependencies]\n# As `m2 pack import-sfz` writes them: data instruments, played by std's Sampler.")
            f.write(deps.rstrip() + "\n")
        shutil.copy(lic, os.path.join(dest, "LICENSE"))
        with open(os.path.join(dest, "README.md"), "w") as f:
            f.write(readme(pack, insts, reps, total_disk, total_dec))
            f.write("\n## What the import said\n\n")
            for i in insts:
                for n in import_notes[i["id"]]:
                    f.write(f"- {i['label']}: {n}\n")
        print(run([m2, "pack", "build", dest], os.path.join(imports, f"build-{pack}.log")).strip())
        print(run([m2, "pack", "check", dest], os.path.join(imports, f"check-{pack}.log")).strip())


if __name__ == "__main__":
    main()
