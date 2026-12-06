"""Cut a demo render into one WAV per instrument (its own bars), for listening one at a time.
  slice.py <render.wav> <plan.json> <out folder>"""
import json, os, sys
import soundfile as sf
path, plan, out = sys.argv[1:4]
x, sr = sf.read(path, dtype="int32", always_2d=True)
os.makedirs(out, exist_ok=True)
for p in json.load(open(plan)):
    a, b = int(p["start_s"] * sr), min(len(x), int((p["start_s"] + p["seconds"]) * sr))
    sf.write(os.path.join(out, p["id"] + ".wav"), x[a:b], sr, subtype="PCM_24")
print(out, len(json.load(open(plan))))
