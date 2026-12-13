"""Measure every source FLAC: rate, channels, frames, peak dB, onset (first sample above peak-40 dB), RMS of the
last 50 ms (dB), DC.  python -I meas.py <samples dir> <out.json>"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import soundfile as sf

def one(p):
    try:
        x, sr = sf.read(p, dtype='float64', always_2d=True)
    except Exception as e:
        return os.path.basename(p), {'error': str(e)}
    info = sf.info(p)
    a = np.abs(x).max(axis=1)
    pk = a.max()
    pdb = 20 * np.log10(pk + 1e-12)
    on = int(np.argmax(a > pk * 0.01)) if pk > 0 else 0
    tail = x[-int(0.05 * sr):]
    tdb = 10 * np.log10(np.mean(tail ** 2) + 1e-20)
    first = 20 * np.log10(np.abs(x[0]).max() + 1e-12)
    return os.path.basename(p), {'sr': sr, 'ch': x.shape[1], 'n': x.shape[0], 'sub': info.subtype, 'peak': round(pdb, 2),
                                 'onset': on, 'tail': round(tdb, 1), 'first': round(first, 1),
                                 'dc': round(float(np.abs(x.mean(axis=0)).max()), 6)}

if __name__ == '__main__':
    d = sys.argv[1]
    files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.flac'))
    with Pool(16) as pool:
        res = dict(pool.map(one, files, chunksize=16))
    json.dump(res, open(sys.argv[2], 'w'), indent=0)
    print(len(res))
