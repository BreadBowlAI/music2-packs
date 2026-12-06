"""How late each staged recording's main attack comes: ms from the start that plays (after the pad) to where its
1 ms level first reaches 20 dB under its peak."""
import sys, os, json, glob
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import proc
for iid in sys.argv[1:]:
    rs = json.load(open(f'/home/jerry/m2-runs/instruments/inst2/guitars/stage/{iid}/recs.json'))
    lat = []
    for r in rs:
        if r['trigger'] != 'attack' or r.get('darken'):
            continue
        x, sr = proc.read(f'/home/jerry/m2-runs/instruments/inst2/guitars/stage/{iid}/samples/{iid}/{r["name"]}.wav')
        x = x[r.get('pad', 0):]
        e = proc.env_rms(x.mean(axis=1), sr, 0.001)
        k = int(np.argmax(e >= e.max() * 10 ** (-20 / 20)))
        lat.append((k / sr * 1000, r['name']))
    lat.sort(reverse=True)
    v = np.array([l[0] for l in lat])
    print(f"{iid:18s} n {len(v)}: median {np.median(v):.1f} ms, 90% {np.percentile(v, 90):.1f}, over 8 ms: {int((v > 8).sum())}, worst {[(round(a, 1), b) for a, b in lat[:4]]}")
