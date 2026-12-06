"""Measure every recording of a source: octave check, pitch (cents from its note), length, onset, how abrupt
its start is, peak, loudness of its first 400 ms (K-weighted), decay times, noise floor, L/R correlation.
Writes stage/survey/<name>.json.   python -I survey2.py <name>"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proc, wavlib, sources2 as S

WORK = os.path.dirname(HERE)
SETS = {
    'steel': lambda: S.meta('steel'), 'nylon': lambda: S.meta('nylon'), 'fsbs': S.fsbs, 'ganjo': S.ganjo,
    'ukulele': S.ukulele, 'darkblack': lambda: S.blackandblue('darkblack'), 'darkblack-rel': lambda: S.blackandblue('darkblack', 'rel'),
    'babyblue': lambda: S.blackandblue('babyblue'), 'fashionbass': S.fashionbass, 'meatbass': S.meatbass,
    'sneakybass': S.sneakybass, 'sitar': S.sitar,
}

def one(r):
    x, sr = proc.read(r['src'])
    m = x.mean(axis=1)
    pk = float(np.abs(x).max())
    o = proc.onset(x, sr, -45)
    out = dict(r, sr=sr, ch=x.shape[1], dur=len(x) / sr, peak_db=proc.db(pk), onset_ms=o / sr * 1000,
               first_db=proc.db(float(np.abs(x[:max(1, int(0.0005 * sr))]).max()) / max(pk, 1e-12)),
               floor_db=proc.db(proc.noise_floor(m, sr) / max(float(np.abs(m).max()), 1e-12)),
               loud=proc.loudness(x, sr, o, 0.4))
    if x.shape[1] == 2:
        out['corr'] = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
    e = proc.env_rms(m, sr, 0.05)
    ipk = int(np.argmax(e))
    for d in (30, 40, 50, 60):
        idx = np.where(e[ipk:] > e.max() * proc.undb(-d))[0]
        out[f't{d}'] = (ipk + int(idx[-1])) / sr if len(idx) else None
    if r['trigger'] == 'attack':
        k = wavlib.octave_of(x, sr, r['note'])
        out['octave'] = k
        f = wavlib.measure_pitch(x, sr, wavlib.hz(r['note']), start_s=-0.25, seg_s=min(1.0, max(0.3, (len(x) - o) / sr - 0.4)))
        out['cents'] = wavlib.cents(f, wavlib.hz(r['note'])) if f else None
    return out

if __name__ == '__main__':
    name = sys.argv[1]
    recs = SETS[name]()
    with Pool(int(os.environ.get('JOBS', '6'))) as p:
        rows = p.map(one, recs, chunksize=4)
    os.makedirs(os.path.join(WORK, 'stage', 'survey'), exist_ok=True)
    json.dump(rows, open(os.path.join(WORK, 'stage', 'survey', name + '.json'), 'w'), indent=0)
    att = [r for r in rows if r['trigger'] == 'attack']
    import collections
    oc = collections.Counter(r.get('octave') for r in att)
    cs = np.array([r['cents'] for r in att if r.get('cents') is not None])
    def med(k, rs=rows):
        v = [r[k] for r in rs if r.get(k) is not None]
        return float(np.median(v)) if v else float('nan')
    print(f"{name}: {len(rows)} files, octave votes {dict(oc)}, cents median {np.median(cs):+.1f} |median| {np.median(abs(cs)):.1f} "
          f"90% {np.percentile(abs(cs), 90):.1f} worst {cs[np.argmax(abs(cs))]:+.1f}, unmeasured {sum(1 for r in att if r.get('cents') is None)}; "
          f"dur {med('dur'):.2f} s, t40 {med('t40'):.2f} t50 {med('t50'):.2f} t60 {med('t60'):.2f}; onset {med('onset_ms'):.1f} ms; "
          f"abrupt (first > -40 dB) {sum(1 for r in rows if r['first_db'] > -40)}; peak {med('peak_db'):.1f}; floor {med('floor_db'):.0f}; "
          f"corr {med('corr'):.2f}; sr {sorted(set(r['sr'] for r in rows))} ch {sorted(set(r['ch'] for r in rows))}")
