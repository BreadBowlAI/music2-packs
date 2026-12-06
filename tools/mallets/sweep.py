"""Two checks no phrase shows: every key at velocity 0.7, one after another (is the keyboard even? in tune?), and one
note at 16 velocities from soft to hard (does the level rise without a jump, does the tone brighten?).

    python -I sweep.py song <pack> [id ...]       writes songs/<pack>-sweep (render it with m2 render)
    python -I sweep.py measure <pack> <render.wav>

Notes are 1 s apart (2 beats at 120 BPM). Measured per hit: peak, loudness (K-weighted, 200 ms after the hit),
brightness (the share of energy above 4 times the note's frequency in the first 50 ms), pitch.
"""
import json
import math
import os
import re
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import demo as D  # noqa: E402

WORK = os.path.dirname(HERE)
GAP = 2.0  # beats between hits


def plan(pack, iid):
    rs, t = D.regions(pack, iid)
    lo = min(k[0] for _, k in rs)
    hi = max(k[1] for _, k in rs)
    roots = sorted({r for r, _ in rs})
    mid = roots[len(roots) // 2]
    keys = list(range(lo, hi + 1))
    vels = [round((i + 1) / 16, 4) for i in range(16)]
    hits = [(k, 0.7) for k in keys] + [(mid, v) for v in vels]
    return hits, len(keys)


def song(pack, ids):
    out = os.path.join(WORK, 'songs', f'{pack}-sweep')
    os.makedirs(os.path.join(out, 'data'), exist_ok=True)
    t, secs, imports, tracks, mix = 0.0, [], [], [], []
    for iid in ids:
        hits, nk = plan(pack, iid)
        length = len(hits) * GAP + 8
        clip = {"clips": [{"id": re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x'), "start": t, "length": length,
                           "notes": [{"pitch": D.note(n), "start": i * GAP, "length": 1.0, "velocity": v}
                                     for i, (n, v) in enumerate(hits)]}]}
        os.makedirs(os.path.join(out, 'data', iid), exist_ok=True)
        json.dump(clip, open(os.path.join(out, 'data', iid, 'notes.json'), 'w'))
        secs.append(dict(id=iid, start=t * 60 / D.BPM, hits=hits, keys=nk, chime=iid == 'tubular-bells'))
        imports.append(D.camel(iid))
        tracks.append(f'const {D.camel(iid)}Track = track("{iid}", {{ name: "{iid}" }}, ({{ lane }}) => {D.camel(iid)}(lane.notes("notes")));')
        mix.append(f'      "{iid}": {D.camel(iid)}Track.out,')
        t += length
    open(os.path.join(out, 'song.ts'), 'w').write(f'''import {{ song, track }} from "@m2/core";
import {{ mixer }} from "std/mix";
import {{ {', '.join(imports)} }} from "@m2/{pack}/instruments";

{chr(10).join(tracks)}

export default song(() =>
  mixer({{
{chr(10).join(mix)}
  }}),
);
''')
    open(os.path.join(out, 'music2.toml'), 'w').write(f'''[project]
name = "{pack} sweep"
format = 1
sample_rate = 48000

[dependencies]
"@m2/core" = "2"
std = "0.10"
"@m2/{pack}" = "0.1"
''')
    open(os.path.join(out, 'data', 'arrangement.json'), 'w').write(json.dumps({"tempo": [{"beat": 0, "bpm": D.BPM}], "meter": []}))
    json.dump(secs, open(os.path.join(out, 'sections.json'), 'w'))
    print(f'{out}: {len(ids)} instruments, {t * 60 / D.BPM:.0f} s')


def measure(pack, wav):
    secs = json.load(open(os.path.join(WORK, 'songs', f'{pack}-sweep', 'sections.json')))
    x, sr = sf.read(wav, always_2d=True)
    res = {}
    for s in secs:
        rows = []
        for i, (n, v) in enumerate(s['hits']):
            a = int((s['start'] + i * GAP * 60 / D.BPM) * sr)
            y = x[a:a + int(0.9 * sr)]
            pk = float(np.abs(y).max())
            if pk < 1e-6:
                rows.append(dict(note=n, vel=v, peak=None))
                continue
            loud = B.loudness(y[:int(0.4 * sr)], sr)
            seg = y[:int(0.05 * sr)].mean(axis=1)
            X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 14)) ** 2
            f = np.arange(len(X)) * sr / (1 << 14)
            bright = 10 * math.log10(X[f > 4 * B.hz(n)].sum() / X.sum() + 1e-12)
            c = B.pitch_of(y, sr, 0, n, 'chime' if s['chime'] else 'fund')
            rows.append(dict(note=n, vel=v, peak=round(B.db(pk), 1), loud=round(loud, 1), bright=round(bright, 1),
                             cents=None if c is None else round(c, 1)))
        res[s['id']] = rows
        keys = rows[:s['keys']]
        vel = rows[s['keys']:]
        L = np.array([r['loud'] for r in keys if r['peak'] is not None])
        # evenness: each key against the median of the 5 keys around it
        dev = []
        for j in range(len(L)):
            nb = L[max(0, j - 2): j + 3]
            dev.append(L[j] - float(np.median(nb)))
        worst = int(np.argmax(np.abs(dev)))
        cs = [r['cents'] for r in keys if r.get('cents') is not None]
        bad = [(D.note(r['note']), r['cents']) for r in keys if r.get('cents') is not None and abs(r['cents']) > 5]
        silent = [D.note(r['note']) for r in keys if r['peak'] is None]
        print(f"\n{s['id']}: {len(keys)} keys {D.note(keys[0]['note'])}-{D.note(keys[-1]['note'])}; loudness {L.min():.1f} to {L.max():.1f} LUFS, "
              f"largest step from its neighbours {dev[worst]:+.1f} dB at {D.note(keys[worst]['note'])}; cents worst "
              f"{max(cs, key=abs) if cs else None} ({len(bad)} over 5: {bad[:6]}); silent keys {silent}")
        print('  velocity sweep on ' + D.note(vel[0]['note']) + ': ' + '  '.join(
            f"{r['vel']:.2f}:{r['loud']:.0f}/{r['bright']:.0f}" for r in vel))
        steps = [b['loud'] - a['loud'] for a, b in zip(vel, vel[1:])]
        print(f"  loudness rises {vel[-1]['loud'] - vel[0]['loud']:.1f} dB from velocity {vel[0]['vel']} to 1; largest step "
              f"{max(steps):+.1f} dB, smallest {min(steps):+.1f} dB; brightness {vel[0]['bright']:.0f} -> {vel[-1]['bright']:.0f} dB")
    json.dump(res, open(os.path.join(WORK, 'songs', f'{pack}-sweep', 'measure.json'), 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'song':
        pk = sys.argv[2]
        song(pk, sys.argv[3:] or sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(D.PACKS, pk, 'instruments'))))
    else:
        measure(sys.argv[2], sys.argv[3])
