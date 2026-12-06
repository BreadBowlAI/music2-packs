"""Render single notes of one instrument, each alone with silence around it, and measure each one's pitch.
    python -I probe.py <pack> <id> <note,…> [harmonics e.g. 1]"""
import json, os, subprocess, sys
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wavlib
from build import WORK, M2
from demo import camel
pack, iid, notes = sys.argv[1], sys.argv[2], [int(n) for n in sys.argv[3].split(',')]
harm = tuple(int(h) for h in sys.argv[4].split(',')) if len(sys.argv) > 4 else None
song = os.path.join(WORK, 'songs', 'probe')
os.makedirs(os.path.join(song, 'data', 'x'), exist_ok=True)
N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
json.dump({"clips": [{"id": "probexxx", "start": 0, "length": 8 * len(notes), "notes": [
    {"pitch": f"{N[n % 12]}{n // 12 - 1}", "start": 8 * i, "length": 4, "velocity": 0.7} for i, n in enumerate(notes)]}]},
    open(os.path.join(song, 'data', 'x', 'notes.json'), 'w'))
open(os.path.join(song, 'data', 'arrangement.json'), 'w').write('{"tempo":[{"beat":0,"bpm":120}],"meter":[]}\n')
open(os.path.join(song, 'music2.toml'), 'w').write(f'[project]\nname = "probe"\nformat = 1\nsample_rate = 48000\n\n[dependencies]\n"@m2/core" = "2"\nstd = "0.10"\n"@m2/{pack}" = {{ path = "../../packs/{pack}" }}\n')
open(os.path.join(song, 'song.ts'), 'w').write(f'import {{ song, track }} from "@m2/core";\nimport {{ mixer }} from "std/mix";\nimport {{ {camel(iid)} }} from "@m2/{pack}/instruments";\nconst x = track("x", ({{ lane }}) => {camel(iid)}(lane.notes("notes")));\nexport default song(() => mixer({{ x: x.out }}));\n')
subprocess.run(['rm', '-f', os.path.join(song, 'music2.lock')])
out = os.path.join(WORK, 'songs', 'probe.wav')
subprocess.run([M2, 'render', song, out], check=True, capture_output=True)
x, sr = sf.read(out, always_2d=True)
for i, n in enumerate(notes):
    seg = x[int(4 * i * sr): int((4 * i + 2) * sr)]
    r = []
    for st, L in ((0.05, 0.3), (0.15, 0.4), (0.5, 1.0)):
        f = wavlib.measure_pitch(seg, sr, wavlib.hz(n), harmonics=harm, start_s=st, seg_s=L)
        r.append(round(wavlib.cents(f, wavlib.hz(n)), 1) if f else None)
    print(f'{iid} note {n}: cents at 0.05 s, 0.15 s, 0.5 s: {r}')
