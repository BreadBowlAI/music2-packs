"""Look for sounds in a recording that aren't the piano's strings (a footstep, a knock, a chair, a
click): the spectrum with the note's overtones masked out (+-35 cents around each, the stiff-string
fit's places), summed 40 Hz-12 kHz, frame by frame (85 ms, hop 21 ms). A frame more than 9 dB over
the median of the frames within 0.6 s around it, after the first 0.45 s (the strike's own noise dies by then), is flagged.
python -I tailcheck.py <folder of wavs> [pattern]"""
import glob, os, re, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pianolib as P
d = sys.argv[1]
pat = sys.argv[2] if len(sys.argv) > 2 else '*-v*.flac'
flags = []
for p in sorted(glob.glob(os.path.join(d, pat))):
    base = os.path.basename(p)
    m = re.match(r'([A-G][s#]?\d)', base)
    n = P.note_of(m.group(1).replace('s', '#'))
    x, sr = sf.read(p, always_2d=True)
    mono = x.mean(axis=1)
    on, _, _ = P.onset(x, sr)
    r = P.pitch_fit(x, sr, n, on + P.pitch_window(n, sr)[0], P.pitch_window(n, sr)[1])
    f0, B = (r['f0'], r['B']) if r else (P.hz(n), 1e-3)
    N, H = 4096, 1024
    f = np.fft.rfftfreq(N, 1 / sr)
    keep = (f > 40) & (f < 12000)
    k = 1
    while True:
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 12500:
            break
        keep &= ~((f > fk * 2 ** (-35 / 1200) - 6) & (f < fk * 2 ** (35 / 1200) + 6))
        k += 1
    w = np.hanning(N)
    frames = []
    for i in range(on, len(mono) - N, H):
        X = np.abs(np.fft.rfft(mono[i:i + N] * w)) ** 2
        frames.append(10 * np.log10(X[keep].sum() + 1e-20))
    e = np.array(frames)
    start = int(0.45 * sr / H)
    span = int(0.6 * sr / H)
    worst = (0, None)
    for i in range(start, len(e)):
        lo, hi = max(start, i - span), min(len(e), i + span)
        ref = np.median(e[lo:hi])
        if e[i] - ref > worst[0]:
            worst = (e[i] - ref, i)
    if worst[0] > 9:
        flags.append((base, round(float(worst[0]), 1), round(worst[1] * H / sr, 2)))
print(len(flags), 'flagged (file, dB over its surroundings, seconds after the onset):')
for f in flags:
    print('  ', f)
