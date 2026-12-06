"""Measure a pack's demo render, instrument by instrument: peak, RMS, clicks, DC, the pitch of
each note played alone, and silence after the last release. Writes renders/<id>.wav for each.

    python -I analyse.py <song folder> <render.wav>
"""
import json, math, os, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wavlib
from build import WORK

K = 20.0

def clicks(x, sr, quiet_at, order=24, block_s=0.02, k=K):
    """Times of clicks: where a linear prediction of the sound (order 24, fitted on each 20 ms
    block) misses by over k times the block's usual miss. A reed's sharp but periodic waveform is
    predicted; a step or a spike isn't. Away from note starts (attacks are meant to be sudden)."""
    from scipy.linalg import solve_toeplitz
    m = x.mean(axis=1)
    n = int(block_s * sr)
    out = []
    for i in range(order, len(m) - n, n):
        seg = m[i - order: i + n]
        if np.abs(seg).max() < 10 ** (-60 / 20):
            continue
        r = np.correlate(seg, seg, 'full')[len(seg) - 1: len(seg) + order]
        if r[0] <= 0:
            continue
        try:
            a = solve_toeplitz(r[:order] + 1e-9 * r[0], r[1:order + 1])
        except Exception:
            continue
        pred = np.convolve(seg, np.concatenate([[0], a]), 'full')[:len(seg)]
        e = (seg - pred)[order:]
        sigma = 1.4826 * np.median(np.abs(e)) + 1e-12
        j = int(np.argmax(np.abs(e)))
        if abs(e[j]) > k * sigma and abs(e[j]) > 10 ** (-66 / 20):
            t = (i + j) / sr
            if any(0 <= t - q < 0.04 for q in quiet_at):
                continue
            out.append(t)
    return out

def main(song, wav):
    secs = json.load(open(os.path.join(song, 'sections.json')))
    x, sr = sf.read(wav, always_2d=True)
    os.makedirs(os.path.join(WORK, 'renders'), exist_ok=True)
    bpm = 120
    rows = []
    for s in secs:
        a = int(s['start'] * sr); b = int((s['start'] + s['seconds']) * sr)
        y = x[a:b]
        sf.write(os.path.join(WORK, 'renders', s['id'] + '.wav'), y, sr, subtype='PCM_24')
        notes = s['notes']
        starts = sorted(set(n[1] * 60 / bpm for n in notes))
        peak = 20 * math.log10(max(np.abs(y).max(), 1e-12))
        act = y[np.abs(y).max(axis=1) > 1e-4]
        rms = 20 * math.log10(max(math.sqrt(float((act ** 2).mean())) if len(act) else 1e-12, 1e-12))
        dc = float(y.mean())
        ends = sorted(set((n[1] + n[2]) * 60 / bpm for n in notes)) if s.get('releases') else []
        cl = clicks(y, sr, starts + ends)
        tail = np.abs(y[-int(0.25 * sr):]).max()
        # pitch: notes that sound alone (no other note starts within their first 0.5 s)
        devs = []
        for n, st, ln, v in (notes if s.get('pitched', True) else []):
            others = [o for o in notes if o is not None and o[1] != st and abs(o[1] - st) < 1.0 and o[1] > st]
            same = [o for o in notes if o[1] == st]
            if len(same) > 1:
                continue
            t0 = st * 60 / bpm
            seg = y[int((t0) * sr): int((t0 + min(ln * 60 / bpm, 2.5)) * sr)]
            f = wavlib.measure_pitch(seg, sr, wavlib.hz(n), harmonics=tuple(s['harmonics']) if s.get('harmonics') else None, start_s=min(0.12, 0.3 * ln * 60 / bpm),
                                     seg_s=max(0.2, min(2.0, ln * 60 / bpm * 0.8)))
            devs.append((n, round(wavlib.cents(f, wavlib.hz(n)), 1) if f else None))
        rows.append(dict(id=s['id'], peak=round(peak, 1), rms=round(rms, 1), dc=dc, clicks=[round(c, 3) for c in cl],
                         tail=float(tail), pitch=devs))
        print(f"{s['id']:24s} peak {peak:6.1f} dBFS  rms {rms:6.1f}  dc {dc:+.1e}  clicks {len(cl)} {[round(c, 2) for c in cl][:6]}"
              f"  end {'silent' if tail == 0 else f'{20 * math.log10(tail):.0f} dB'}  cents {[d for _, d in devs]}")
    json.dump(rows, open(os.path.join(song, 'analysis.json'), 'w'), indent=1)
    whole = 20 * math.log10(max(np.abs(x).max(), 1e-12))
    print(f"whole render: peak {whole:.1f} dBFS, {len(x) / sr:.1f} s")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
