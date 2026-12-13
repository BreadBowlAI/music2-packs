"""Specs for the probe songs: every key at three velocities; one note through all 127 velocities'
layers; chords at velocity 0.8. python -I probes.py <out folder>"""
import json, os, sys
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
P = dict(pack="@m2/grand-piano", version="0.2", fn="grandPiano", name="Grand Piano", id="piano")
U = dict(pack="@m2/classic-keys", version="0.1", fn="uprightPiano", name="Upright Piano", id="piano")
# keys: A0..C8, each 1.5 s long, one every 2.5 s, at 0.3, 0.6 and 0.85
keys = []
t = 0.0
for vel in (0.3, 0.6, 0.85):
    for k in range(21, 109):
        keys.append([k, t, 1.5, vel]); t += 2.5
# layers: C2, C4, A5 at every 8th velocity from 0.05 to 1.0, 2 s long, one every 3 s
lay = []
t = 0.0
for k in (36, 60, 81):
    for i in range(20):
        v = round(0.05 + i * 0.05, 3)
        lay.append([k, t, 2.0, v]); t += 3.0
# chords: a wide pop voicing at 0.8 (C2 G2 / C4 E4 G4 C5 E5), and a 7-note cluster at 1.0, 3 s each
ch = []
for i, (notes, vel) in enumerate([([36, 43, 60, 64, 67, 72, 76], 0.8), ([41, 48, 57, 60, 65, 69, 72], 0.8),
                                  ([36, 43, 48, 55, 60, 64, 67, 72, 76, 79], 0.8),
                                  ([36, 43, 48, 55, 60, 64, 67, 72, 76, 79], 1.0)]):
    for n in notes:
        ch.append([n, i * 4.0, 3.0, vel])
for nm, notes in (('keys', keys), ('layers', lay), ('chords', ch)):
    json.dump(dict(name=f"grand {nm}", bpm=60, tracks=[dict(P, notes=notes)]), open(os.path.join(out, f'grand-{nm}.json'), 'w'))
    json.dump(dict(name=f"upright {nm}", bpm=60, tracks=[dict(U, notes=notes)]), open(os.path.join(out, f'upright-{nm}.json'), 'w'))
json.dump(dict(keys=keys, layers=lay, chords=ch), open(os.path.join(out, 'notes.json'), 'w'))
print('ok')
