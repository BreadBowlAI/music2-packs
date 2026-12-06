"""The orch track's level rule, measured on the rendered instrument: a mezzo-forte note (velocity 80) every 3rd key
across its range, each held 1 s, 3 s apart; its loudness as the orch track measured it (a held sound: the median
momentary loudness, 400 ms windows, of its held second; a struck or short one: its loudest 200 ms). Prints each
instrument's median mf note.

    python -I mfnote.py song <pack> [id ...]     then render songs/<pack>-mf
    python -I mfnote.py measure <pack> <render.wav>
"""
import json, math, os, re, sys
import numpy as np, soundfile as sf
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B, demo as D
WORK = os.path.dirname(HERE)
GAP = 6.0  # beats


def momentary(x, sr, window):
    (b1, a1), (b2, a2) = B.k_filter(sr)
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    p = (y ** 2).sum(axis=1)
    w, h = int(window * sr), int(0.05 * sr)
    if len(p) < w:
        p = np.concatenate([p, np.zeros(w - len(p))])
    c = np.concatenate([[0.0], np.cumsum(p)])
    idx = np.arange(0, len(p) - w + 1, h)
    return -0.691 + 10 * np.log10((c[idx + w] - c[idx]) / w + 1e-20)


def song(pack, ids):
    out = os.path.join(WORK, 'songs', f'{pack}-mf')
    os.makedirs(os.path.join(out, 'data'), exist_ok=True)
    t, secs, imports, tracks, mix = 0.0, [], [], [], []
    for iid in ids:
        rs, toml = D.regions(pack, iid)
        held = 'loop = ' in toml
        if iid in D.KITS:
            keys = sorted({k[0] for _, k in rs if k})
        else:
            lo, hi = min(r for r, _ in rs), max(r for r, _ in rs)
            keys = list(range(lo, hi + 1, 3))
        notes = [{"pitch": D.note(k), "start": i * GAP, "length": 2.0, "velocity": round(80 / 127, 4)} for i, k in enumerate(keys)]
        length = len(keys) * GAP + 4
        os.makedirs(os.path.join(out, 'data', iid), exist_ok=True)
        json.dump({"clips": [{"id": re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x'), "start": t, "length": length, "notes": notes}]},
                  open(os.path.join(out, 'data', iid, 'notes.json'), 'w'))
        secs.append(dict(id=iid, start=t * 60 / D.BPM, n=len(keys), held=held))
        imports.append(D.camel(iid))
        tracks.append(f'const {D.camel(iid)}Track = track("{iid}", {{ name: "{iid}" }}, ({{ lane }}) => {D.camel(iid)}(lane.notes("notes")));')
        mix.append(f'      "{iid}": {D.camel(iid)}Track.out,')
        t += length
    open(os.path.join(out, 'song.ts'), 'w').write('import { song, track } from "@m2/core";\nimport { mixer } from "std/mix";\n'
        f'import {{ {", ".join(imports)} }} from "@m2/{pack}/instruments";\n\n' + '\n'.join(tracks) + '\n\nexport default song(() =>\n  mixer({\n'
        + '\n'.join(mix) + '\n  }),\n);\n')
    open(os.path.join(out, 'music2.toml'), 'w').write(f'[project]\nname = "{pack} mf"\nformat = 1\nsample_rate = 48000\n\n[dependencies]\n"@m2/core" = "2"\nstd = "0.10"\n"@m2/{pack}" = "0.1"\n')
    open(os.path.join(out, 'data', 'arrangement.json'), 'w').write(json.dumps({"tempo": [{"beat": 0, "bpm": D.BPM}], "meter": []}))
    json.dump(secs, open(os.path.join(out, 'sections.json'), 'w'))


def measure(pack, wav):
    secs = json.load(open(os.path.join(WORK, 'songs', f'{pack}-mf', 'sections.json')))
    x, sr = sf.read(wav, always_2d=True)
    res = {}
    for s in secs:
        L = []
        for i in range(s['n']):
            a = int((s['start'] + i * GAP * 60 / D.BPM) * sr)
            y = x[a:a + int(1.0 * sr)]
            if np.abs(y).max() < 1e-6:
                continue
            if s['held']:
                m = momentary(y, sr, 0.4)
                L.append(float(np.median(m[m > m.max() - 6])))
            else:
                L.append(float(momentary(x[a:a + int(1.5 * sr)], sr, 0.2).max()))
        res[s['id']] = round(float(np.median(L)), 1)
        print(f"{s['id']:22s} mf note (velocity 80) median {res[s['id']]:6.1f} LUFS over {len(L)} notes ({'held' if s['held'] else 'struck/short'})")
    return res


if __name__ == '__main__':
    if sys.argv[1] == 'song':
        pk = sys.argv[2]
        song(pk, sys.argv[3:] or sorted(f[:-5] for f in os.listdir(os.path.join(D.PACKS, pk, 'instruments'))))
    else:
        measure(sys.argv[2], sys.argv[3])
