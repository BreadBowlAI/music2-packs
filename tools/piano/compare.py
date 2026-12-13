"""Compare two Salamander sources on the 8 kept layers, from their analyse.py CSVs:
loudness span, brightness by layer, the C3/F#3 tone breaks, tuning spread, noise floor.
python -I compare.py <a.csv> <b.csv>"""
import csv, math, statistics as st, sys
L = [1, 2, 4, 6, 9, 12, 14, 16]
def load(p):
    return {(int(r['note']), int(r['layer'])): r for r in csv.DictReader(open(p))}
A, B = load(sys.argv[1]), load(sys.argv[2])
notes = sorted(set(n for n, _ in A))
for nm, D in (('a', A), ('b', B)):
    lu = [st.median(float(D[(n, v)]['lufs400']) for n in notes) for v in L]
    ce = [st.median(float(D[(n, v)]['centroid300']) for n in notes) for v in L]
    fl = st.median(float(D[(n, v)]['floor_db']) for n in notes for v in L)
    pk = [st.median(float(D[(n, v)]['peak_db']) for n in notes) for v in L]
    snr = st.median(float(D[(n, v)]['lufs400']) - float(D[(n, v)]['floor_db']) for n in notes for v in L)
    worst_snr = min((float(D[(n, v)]['lufs400']) - float(D[(n, v)]['floor_db']), n, v) for n in notes for v in L)
    cs = [float(D[(n, v)]['cents']) for n in notes for v in L if D[(n, v)]['cents'] not in ('', None)]
    on = [float(D[(n, v)]['onset_ms']) for n in notes for v in L]
    print(f"[{nm}] loudness by layer {['%.1f' % x for x in lu]}")
    print(f"     brightness by layer {['%.0f' % x for x in ce]}; peak by layer {['%.1f' % x for x in pk]}")
    print(f"     noise floor median {fl:.1f} dBFS; loudness over floor median {snr:.1f} dB, worst {worst_snr[0]:.1f} ({worst_snr[1]} v{worst_snr[2]}); cents spread {min(cs):+.1f}..{max(cs):+.1f}; onset {min(on):.1f}-{max(on):.1f} ms")
    # tone breaks: each note's brightness against the line through the two zones each side, per layer
    br = []
    for v in L:
        for i, n in enumerate(notes):
            if n < 33 or n > 96: continue
            nb = [notes[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(notes)]
            xs = [(m, math.log2(float(D[(m, v)]['centroid300']))) for m in nb]
            mx = sum(a for a, _ in xs) / len(xs); my = sum(b for _, b in xs) / len(xs)
            sl = sum((a - mx) * (b - my) for a, b in xs) / sum((a - mx) ** 2 for a, _ in xs)
            d = 1200 * (math.log2(float(D[(n, v)]['centroid300'])) - (my + sl * (n - mx)))
            br.append((abs(d), D[(n, v)]['name'], v, d))
    br.sort(reverse=True)
    print(f"     tone breaks over 300 cents: {sum(1 for b in br if b[0] > 300)}; worst: " + ', '.join(f"{b[1]} v{b[2]} {b[3]:+.0f}" for b in br[:6]))
    sub = sorted(float(D[(n, v)]['sub20_db']) for n in notes for v in L)
    und = sorted(float(D[(n, v)]['under_note_db']) for n in notes for v in L if D[(n, v)]['under_note_db'])
    print(f"     energy under 20 Hz against the rest: median {st.median(sub):.1f} dB, worst {sub[-1]:.1f}; 20 Hz to half the note: median {st.median(und):.1f}, worst {und[-1]:.1f}")
