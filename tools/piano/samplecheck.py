"""Check every recording in the pack: its first and last samples (a fade, no step), DC, peak,
length, and clicks inside it (a second difference far over the sound around it).
python -I samplecheck.py <pack folder>"""
import os, sys, glob
import numpy as np
import soundfile as sf
d = os.path.join(sys.argv[1], 'samples', 'grand-piano')
rows = []
for p in sorted(glob.glob(os.path.join(d, '*.flac'))):
    x, sr = sf.read(p, always_2d=True)
    pk = np.abs(x).max()
    first = np.abs(x[0]).max(); last = np.abs(x[-1]).max()
    dc = abs(x.mean())
    worst = 0.0
    for ch in range(x.shape[1]):
        d2 = np.abs(np.diff(x[:, ch], 2))
        w = int(sr * 0.02)
        local = np.sqrt(np.convolve(d2 ** 2, np.ones(w) / w, mode='same')) + 1e-9
        r = np.where(d2 > 10 ** (-70 / 20), d2 / local, 0)
        # skip the first 20 ms: the hammer's strike is the sharpest thing in a piano, by design
        worst = max(worst, float(r[int(0.02 * sr):].max()) if len(r) > int(0.02 * sr) else 0)
    rows.append((os.path.basename(p), len(x) / sr, 20 * np.log10(pk), 20 * np.log10(first + 1e-12), 20 * np.log10(last + 1e-12), 20 * np.log10(dc + 1e-12), worst))
print(f"{len(rows)} files; length {min(r[1] for r in rows):.2f}-{max(r[1] for r in rows):.2f} s; peak max {max(r[2] for r in rows):.2f} dBFS")
print(f"first sample: loudest {max(r[3] for r in rows):.1f} dBFS; last sample: loudest {max(r[4] for r in rows):.1f} dBFS; DC loudest {max(r[5] for r in rows):.1f} dBFS")
bad = sorted(rows, key=lambda r: -r[6])[:6]
print('largest click ratio after the strike:', ', '.join(f"{r[0]} {r[6]:.1f}" for r in bad))
tot = sum(os.path.getsize(os.path.join(d, r[0])) for r in rows)
dec = sum(r[1] for r in rows) * 48000 * 2 * 4
print(f"on disk {tot/1e6:.0f} MB; in memory (32-bit) {dec/1e6:.0f} MB")
