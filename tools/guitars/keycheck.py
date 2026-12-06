"""Every key of each instrument alone, at a velocity inside each layer, rendered through music2: its pitch
(cents from the key), its loudness (K-weighted, first 400 ms) and peak, so tuning and levels can be read across
the keyboard and between layers, as played. Scratch song songs/<pack>-keys; prints a table and a summary.

    python -I keycheck.py <specs module> [ids...]     (M2 and HOME from env.sh)
"""
import json, math, os, re, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proc, wavlib
from rec import load, PACKS, WORK, M2, nname
from demo2 import camel, roots

BPM = 120
ON, GAP = 1.6, 1.4  # beats: a note, then silence for its release

def layer_vels(sp, toml):
    vs = sorted(set(tuple(map(int, re.findall(r'\d+', v))) for v in re.findall(r'^velocity = (\[.*\])', toml, re.M)))
    return [round((lo + hi) / 2 / 127, 3) for lo, hi in vs] or [0.8]

def main(mod, ids):
    pack = mod.PACK
    song = os.path.join(WORK, 'songs', f'{pack}-keys')
    os.makedirs(os.path.join(song, 'data'), exist_ok=True)
    sps = [sp for sp in mod.INSTRUMENTS if (not ids or sp['id'] in ids) and os.path.exists(os.path.join(PACKS, pack, 'instruments', sp['id'] + '.toml'))]
    t = 0.0
    plan, imports, tracks, mix = [], [], [], []
    for sp in sps:
        iid = sp['id']
        toml = open(os.path.join(PACKS, pack, 'instruments', iid + '.toml')).read()
        rs = roots(iid, pack)
        lo, hi = sp.get('demo', {}).get('keys', (rs[0], rs[-1]))
        vels = sp.get('check_vels') or layer_vels(sp, toml)
        rel = float(re.search(r'^release = ([\d.]+)', toml, re.M).group(1)) if re.search(r'^release = ', toml, re.M) else 0.05
        gap = max(GAP, (rel + 0.3) * BPM / 60)
        notes = []
        b = 0.0
        for v in vels:
            for n in range(lo, hi + 1):
                notes.append((n, b, ON, v))
                b += ON + gap
        cid = re.sub(r'[^a-z0-9]', '', iid)[:8].ljust(8, 'x')
        clip = {"clips": [{"id": cid, "start": t, "length": b + 4, "notes": [{"pitch": nname(n), "start": s, "length": l, "velocity": v} for n, s, l, v in notes]}]}
        os.makedirs(os.path.join(song, 'data', iid), exist_ok=True)
        json.dump(clip, open(os.path.join(song, 'data', iid, 'notes.json'), 'w'))
        plan.append(dict(id=iid, start=t, notes=notes, harm=sp.get('check_harmonics'), gap=gap,
                         pskip=sp.get('pitch', {}).get('skip', 0.1), plen=sp.get('pitch', {}).get('len', 0.7)))
        imports.append(camel(iid))
        tracks.append(f'const {camel(iid)}Track = track("{iid}", {{ name: "{sp["label"]}" }}, ({{ lane }}) => {camel(iid)}(lane.notes("notes")));')
        mix.append(f'      "{iid}": {camel(iid)}Track.out,')
        t += b + 4
    open(os.path.join(song, 'song.ts'), 'w').write(f'''import {{ song, track }} from "@m2/core";
import {{ mixer }} from "std/mix";
import {{ {', '.join(imports)} }} from "@m2/{pack}/instruments";

{chr(10).join(tracks)}

export default song(() =>
  mixer({{
{chr(10).join(mix)}
  }}),
);
''')
    open(os.path.join(song, 'music2.toml'), 'w').write(f'''[project]
name = "{pack} keys"
format = 1
sample_rate = 48000

[dependencies]
"@m2/core" = "2"
std = "0.10"
"@m2/{pack}" = "0.1"
''')
    open(os.path.join(song, 'data', 'arrangement.json'), 'w').write(json.dumps({"tempo": [{"beat": 0, "bpm": BPM}], "meter": []}) + '\n')
    if os.path.exists(os.path.join(song, 'music2.lock')):
        os.remove(os.path.join(song, 'music2.lock'))
    subprocess.run([M2, 'pack', 'lock', song], check=True, capture_output=True)
    wav = os.path.join(WORK, 'stage', f'{pack}-keys.wav')
    p = subprocess.run([M2, 'render', song, wav], capture_output=True, text=True)
    if p.returncode:
        print(p.stdout, p.stderr)
        raise SystemExit('render failed')
    x, sr = sf.read(wav, always_2d=True)
    spb = 60 / BPM
    summary = []
    for pl in plan:
        rows = []
        for n, b, l, v in pl['notes']:
            a = int((pl['start'] + b) * spb * sr)
            seg = x[a: a + int((l + pl['gap'] * 0.9) * spb * sr)]
            o = proc.onset(seg, sr)
            c, _ = wavlib.note_pitch4(seg, sr, wavlib.hz(n), o / sr, min(pl['plen'], l * spb - pl['pskip']), pl['pskip'], span=60)
            # a second opinion: YIN's period (time domain), median of three windows, where its resolution is fine
            ys = []
            m = seg.mean(axis=1)
            for k in range(3):
                a0 = o + int((0.1 + k * 0.15) * sr)
                y = wavlib.yin(m[a0: a0 + int(max(0.1, 6 / wavlib.hz(n)) * sr) + int(sr / wavlib.hz(n - 2))], sr,
                               fmin=wavlib.hz(n - 1.5), fmax=wavlib.hz(n + 1.5))
                if y:
                    ys.append(wavlib.cents(y, wavlib.hz(n)))
            yc = float(np.median(ys)) if ys and wavlib.hz(n) < 700 else None
            ld = proc.loudness(seg, sr, 0, 0.4)
            pk = proc.db(float(np.abs(seg).max()))
            # a click at the note's end: the largest sample step in the 20 ms after the gate closes, against the note's own
            rows.append((n, v, c, ld, pk, yc))
        cs = np.array([r[2] for r in rows if r[2] is not None])
        bad = [(nname(r[0]), r[1], round(r[2], 1)) for r in rows if r[2] is not None and abs(r[2]) > 5]
        none = [(nname(r[0]), r[1]) for r in rows if r[2] is None]
        ybad = [(nname(r[0]), r[1], round(r[5], 1)) for r in rows if r[5] is not None and abs(r[5]) > 5]
        print(f"{pl['id']}: YIN's second opinion (notes under 700 Hz): {sum(1 for r in rows if r[5] is not None)} measured, "
              f"|median| {np.median([abs(r[5]) for r in rows if r[5] is not None]):.1f} c, over 5 c: {ybad}")
        print(f"\n{pl['id']}: {len(rows)} notes; pitch |median| {np.median(np.abs(cs)):.1f} c, worst {cs[np.argmax(np.abs(cs))]:+.1f} c, "
              f"{len(bad)} over 5 c {bad}, unmeasured {none}")
        vels = sorted(set(r[1] for r in rows))
        for v in vels:
            lv = [(r[0], r[3]) for r in rows if r[1] == v]
            ld = np.array([q[1] for q in lv])
            d = np.abs(np.diff(ld))
            jumps = [(nname(lv[i][0]), nname(lv[i + 1][0]), round(ld[i + 1] - ld[i], 1)) for i in range(len(d)) if d[i] > 3]
            print(f"  velocity {v:.2f}: loudness median {np.median(ld):6.1f}, range {ld.min():6.1f} .. {ld.max():6.1f}, "
                  f"note-to-note step median {np.median(d):.1f} max {d.max():.1f} dB; steps over 3 dB {jumps}")
            print('    ' + ' '.join(f"{nname(q[0])}:{q[1]:.0f}" for q in lv))
        # layers at the same key: loudness steps between velocities
        steps = []
        for a, b in zip(vels, vels[1:]):
            da = {r[0]: r[3] for r in rows if r[1] == a}
            db = {r[0]: r[3] for r in rows if r[1] == b}
            dd = [db[k] - da[k] for k in da if k in db]
            steps.append(f"{a:.2f}->{b:.2f}: {np.median(dd):+.1f} dB (from {min(dd):+.1f} to {max(dd):+.1f})")
        print('  between velocities, same key: ' + '; '.join(steps))
        pk = max(r[4] for r in rows)
        summary.append((pl['id'], np.median(np.abs(cs)), float(cs[np.argmax(np.abs(cs))]), len(bad), pk))
    # clicks anywhere but at a note's start (an attack is meant to be sudden): at the ends, in the releases, in the tails
    from analyse2 import clicks
    for pl in plan:
        a = int(pl['start'] * spb * sr)
        b = int((pl['start'] + max(n[1] + n[2] for n in pl['notes']) + pl['gap'] + 4) * spb * sr)
        starts = [(n[1]) * spb for n in pl['notes']]
        cl = clicks(x[a:b], sr, starts)
        print(f"{pl['id']}: clicks away from note starts: {len(cl)} {[round(c, 2) for c in cl][:8]}")
    print('\nsummary: ' + '; '.join(f"{i}: |med| {m:.1f} worst {w:+.1f} over5 {b} peak {p:.1f}" for i, m, w, b, p in summary))

if __name__ == '__main__':
    main(load(sys.argv[1]), sys.argv[2:])
