"""Measure candidate mallet recordings, file by file: format, length, peak, noise floor, how the file starts and
ends, DC, pitch against the note it should sound, brightness and ring. One CSV a set in meas/, and a summary.

    python -I measure.py [set ...]

Sets are defined below (SETS): each a list of (path, named note, layer, take). `shift` is how far the
sounding note is from the named one (semitones), found by `octave` (the octave whose fundamental stands out
most) unless given. Pitch: 'fund' measures the fundamental itself (bars, plates, pans: their overtones are
not whole multiples, so only the fundamental tells the pitch); 'chime' measures the 4th mode of a tubular
bell, which sits an octave above the strike note we hear.
"""
import csv, glob, math, os, re, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
VSCO = '/home/jerry/m2-runs/instruments/orch/src/vsco/Percussion'
VCSL = '/home/jerry/m2-runs/instruments/world/src/vcsl/Idiophones/Struck Idiophones'
SRC = '/home/jerry/m2-runs/instruments/inst2/sources'
CELESTA_SF2 = '/home/jerry/m2-runs/instruments/inst2/research/work/celesta-sf2'
PAN = SRC + '/jlearman-steeldrum/x/jlearman.SteelDrum-dc15a36ad69a43b0d240fcbd0cc78fbc61b2b47e/flac'

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def midi(name):
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d)', name)
    n = NOTE[m.group(1).upper()] + {'#': 1, 'b': -1, '': 0}[m.group(2)]
    return n + 12 * (int(m.group(3)) + 1)


def mname(m):
    return f'{NAMES[m % 12]}{m // 12 - 1}'


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def grab(folder, rx, layer_fn, take_fn=lambda m: 1, note_group='note'):
    out = []
    for p in sorted(glob.glob(os.path.join(folder, '**', '*'), recursive=True)):
        m = re.search(rx, os.path.basename(p))
        if not m:
            continue
        out.append((p, midi(m.group(note_group)), layer_fn(m), take_fn(m)))
    return out


DYN3 = {'soft': 1, 'quiet': 1, 'med': 2, 'medium': 2, 'loud': 3}


def sets():
    S = {}
    S['vsco-marimba'] = dict(files=grab(f'{VSCO}/Marimba', r'_(?P<note>[A-G]#?\d)_(loud)_01\.wav$', lambda m: 'loud'), pitch='fund')
    S['vcsl-marimba'] = dict(files=grab(f'{VCSL}/Marimba', r'_(?P<note>[A-G]#?\d)_(soft|med|loud)_01\.wav$', lambda m: m.group(2)), pitch='fund')
    S['vsco-xylophone'] = dict(files=grab(f'{VSCO}/Xylo', r'_(?P<note>[A-G]#?\d)_(ff)_01_far\.wav$', lambda m: 'medium-ff'), pitch='fund')
    S['vcsl-xylophone'] = dict(files=grab(f'{VCSL}/Xylophone', r'Xylo_(Soft|Medium|Hard)_(?P<note>[A-G]#?\d)_(pp|ff)_01_far\.wav$',
                                          lambda m: f'{m.group(1).lower()}-{m.group(3)}'), pitch='fund')
    S['vsco-glockenspiel'] = dict(files=grab(f'{VSCO}/Glock', r'glock_medium_(?P<note>[A-G]#?\d)\.wav$', lambda m: 'medium'), pitch='fund')
    S['vcsl-glockenspiel'] = dict(files=grab(f'{VCSL}/Glockenspiel', r'glock_(soft|medium|loud)_(?P<note>[A-G]#?\d)_0(\d)\.wav$',
                                             lambda m: m.group(1), lambda m: int(m.group(3))), pitch='fund')
    S['vsco-tubular-bells'] = dict(files=grab(VSCO, r'^TB_hit_(?P<note>[A-G]#?\d)_v(\d)_rr(\d)\.wav$', lambda m: f'v{m.group(2)}',
                                              lambda m: int(m.group(3))), pitch='chime', shift=0)
    S['vcsl-tubular-bells-2'] = dict(files=grab(f'{VCSL}/Tubular Bells 2', r'^TB_hit_(?P<note>[A-G]#?\d)_v(\d)_(\d)\.wav$',
                                                lambda m: f'v{m.group(2)}', lambda m: int(m.group(3))), pitch='chime', shift=0)
    S['vcsl-tubular-bells-1'] = dict(files=grab(f'{VCSL}/Tubular Bells 1', r'^chimes_(?P<note>[A-G]#?\d)_(pp|p|f|ff|fff)_rr(\d)\.wav$',
                                                lambda m: m.group(2), lambda m: int(m.group(3))), pitch='chime', shift=0)
    S['vsco-vibraphone'] = dict(files=[(p, midi('F3'), 'v1', i + 1) for i, p in enumerate(sorted(glob.glob(f'{VSCO}/vibraring_v1_rr*.wav')))],
                                pitch='fund', shift=None)
    S['vcsl-vibraphone'] = dict(files=grab(f'{VCSL}/Vibraphone/Soft Mallets', r'Vibes_soft_(?P<note>[A-G]#?\d)_v(\d)_rr(\d)', lambda m: f'soft-v{m.group(2)}',
                                           lambda m: int(m.group(3)))
                                + grab(f'{VCSL}/Vibraphone/Hard Mallets', r'Vibes_hard_(?P<note>[A-G]#?\d)_v(\d)_rr(\d)', lambda m: f'hard-v{m.group(2)}',
                                       lambda m: int(m.group(3))), pitch='fund')
    # the celesta's finished set (the SF2's samples, written out L and R by research/sf2read.py): read in pairs
    S['celesta-sf2'] = dict(files=[(p, midi(re.search(r'_([A-G]#?\d)_rr1L', p).group(1)), 'one', 1)
                                   for p in sorted(glob.glob(f'{CELESTA_SF2}/*_rr1L.wav')) if re.search(r'_[A-G]#?\d_rr1L', p)],
                            pitch='fund', shift=0, pair=True)
    S['steel-pan'] = dict(files=pan_files(), pitch='fund', shift=0)
    return S


def pan_files():
    out = []
    for p in sorted(glob.glob(f'{PAN}/*.flac')):
        m = re.match(r'(?:jsdb|SteelDrum)_(\d{3})_[_A-Gb]{2}\d_(\d)(a?)(?:-(\d))?\.flac$', os.path.basename(p))
        if not m:
            continue
        out.append((p, int(m.group(1)), m.group(2) + m.group(3), int(m.group(4) or 0)))
    return out


def read(p, pair=False):
    x, sr = sf.read(p, dtype='float64', always_2d=True)
    if pair:
        y, _ = sf.read(p.replace('rr1L', 'rr1R'), dtype='float64', always_2d=True)
        n = min(len(x), len(y))
        x = np.concatenate([x[:n], y[:n]], axis=1)
    return x, sr, sf.info(p)


def env_db(m, sr, ms=50):
    n = max(1, int(sr * ms / 1000))
    k = len(m) // n
    r = np.sqrt(np.mean(m[:k * n].reshape(k, n) ** 2, axis=1))
    return 20 * np.log10(np.maximum(r, 1e-12)), n


def spectrum(m, sr, a, b):
    seg = m[a:b]
    n = len(seg)
    nfft = 1 << int(math.ceil(math.log2(max(n, 2048) * 4)))
    X = np.abs(np.fft.rfft(seg * np.hanning(n), nfft)) + 1e-20
    return X, sr / nfft


def peak_near(X, df, f, cents):
    lo, hi = int(f * 2 ** (-cents / 1200) / df), int(f * 2 ** (cents / 1200) / df) + 1
    if lo < 2 or hi >= len(X) - 1:
        return None, 0.0
    k = lo + int(np.argmax(X[lo:hi]))
    a, b, c = np.log(X[k - 1]), np.log(X[k]), np.log(X[k + 1])
    d = a - 2 * b + c
    p = 0.5 * (a - c) / d if d != 0 else 0.0
    return (k + p) * df, float(X[k])


def prominence(X, df, f, cents=40):
    """How far (dB) the strongest peak within `cents` of f stands over the median spectrum around it."""
    fk, lv = peak_near(X, df, f, cents)
    if not fk:
        return -99.0
    lo, hi = int(f * 0.8 / df), int(f * 1.25 / df) + 1
    return 20 * math.log10(lv / np.median(X[lo:hi]))


def onset_of(m, pk, rel_db=-40.0):
    idx = np.where(np.abs(m) > pk * 10 ** (rel_db / 20))[0]
    return int(idx[0]) if len(idx) else 0


def octave(m, sr, o, note):
    """The shift (-12, 0, 12, 24) of the lowest octave whose fundamental stands out (14 dB over the spectrum
    around it), 150-650 ms after the onset; else the one that stands out most."""
    X, df = spectrum(m, sr, o + int(0.15 * sr), min(len(m), o + int(0.65 * sr)))
    pr = {k: prominence(X, df, hz(note + k)) for k in (-12, 0, 12, 24) if 30 < hz(note + k) < sr * 0.45}
    for k in sorted(pr):
        if pr[k] >= 14:
            return k
    return max(pr, key=pr.get)


def measure(p, note, layer, take, pitch, shift, pair):
    x, sr, info = read(p, pair)
    m = x.mean(axis=1)
    pk = float(np.abs(x).max())
    o = onset_of(m, pk)
    e, n = env_db(m, sr)
    # the noise floor: the quietest 50 ms blocks that aren't digital silence (a gated or faded end)
    live = e[:-1][e[:-1] > -140]
    floor = float(np.percentile(live, 2)) if len(live) else -140.0
    first = 20 * math.log10(max(abs(m[0]), 1e-12) / pk)
    last10 = m[-int(0.01 * sr):]
    end_db = 20 * math.log10(max(float(np.sqrt(np.mean(last10 ** 2))), 1e-12) / pk)
    dc = float(m.mean()) / pk
    if shift is None:
        shift = octave(m, sr, o, note)
    sounding = note + shift
    # pitch: 50 ms after the onset (past the mallet's knock), for up to 1 s or 60 periods
    a = o + int(0.05 * sr)
    b = min(len(m), a + int(min(1.0, max(0.35, 60 / hz(sounding))) * sr))
    X, df = spectrum(m, sr, a, b)
    if pitch == 'chime':
        f4, _ = peak_near(X, df, hz(sounding + 12), 70)
        f = f4 / 2 if f4 else None
    else:
        f, _ = peak_near(X, df, hz(sounding), 70)
    cents = 1200 * math.log2(f / hz(sounding)) if f else float('nan')
    # brightness: spectral centroid of the first 300 ms after the onset (to 12 kHz)
    Xb, dfb = spectrum(m, sr, o, min(len(m), o + int(0.3 * sr)))
    kmax = int(12000 / dfb)
    pw = Xb[1:kmax] ** 2
    fr = np.arange(1, kmax) * dfb
    centroid = float((pw * fr).sum() / pw.sum())
    # ring: from the loudest 50 ms block to the first block 40 (60) dB under it
    i0 = int(np.argmax(e))
    top = e[i0]

    def fall(d):
        w = np.where(e[i0:] < top - d)[0]
        return (w[0] * n) / sr if len(w) else float('nan')
    # loudness of the attack: RMS of the first 300 ms after the onset
    att = m[o:o + int(0.3 * sr)]
    att_db = 20 * math.log10(max(float(np.sqrt(np.mean(att ** 2))), 1e-12))
    return dict(file=os.path.basename(p), named=mname(note), sounding=mname(sounding), midi=sounding, shift=shift,
                layer=layer, take=take, sr=sr, bits=info.subtype, ch=x.shape[1], seconds=round(len(m) / sr, 2),
                peak_db=round(20 * math.log10(pk), 2), att_db=round(att_db, 2), floor_db=round(floor, 1),
                floor_under_peak=round(floor - 20 * math.log10(pk), 1), onset_ms=round(1000 * o / sr, 1),
                first_db=round(first, 1), end_db=round(end_db, 1), dc=round(dc, 5), cents=round(cents, 1),
                centroid_hz=round(centroid), centroid_x_f0=round(centroid / hz(sounding), 2),
                ring40_s=round(fall(40), 2), ring60_s=round(fall(60), 2))


def summary(name, rows):
    notes = sorted({r['midi'] for r in rows})
    layers = sorted({r['layer'] for r in rows}, key=str)
    print(f"\n== {name}: {len(rows)} files, {len(notes)} notes {mname(notes[0])}-{mname(notes[-1])} (sounding), shift(s) "
          f"{sorted({r['shift'] for r in rows})}, {rows[0]['sr']} Hz {sorted({r['bits'] for r in rows})} {sorted({r['ch'] for r in rows})} ch")
    gaps = [b - a for a, b in zip(notes, notes[1:])]
    print(f"   notes: {' '.join(mname(n) for n in notes)}; gaps {min(gaps) if gaps else 0}-{max(gaps) if gaps else 0} semitones")
    for L in layers:
        rs = [r for r in rows if r['layer'] == L]
        cs = np.array([r['cents'] for r in rs if not math.isnan(r['cents'])])
        takes = max(sum(1 for r in rs if r['midi'] == n) for n in {r['midi'] for r in rs})
        print(f"   layer {L!s:10s}: {len(rs):3d} files, {len({r['midi'] for r in rs}):2d} notes, takes<= {takes}, peak med {np.median([r['peak_db'] for r in rs]):6.1f} dBFS,"
              f" attack rms med {np.median([r['att_db'] for r in rs]):6.1f}, floor under peak med {np.median([r['floor_under_peak'] for r in rs]):6.1f} dB,"
              f" centroid med {np.median([r['centroid_hz'] for r in rs]):5.0f} Hz ({np.median([r['centroid_x_f0'] for r in rs]):.2f} x f0),"
              f" ring40 med {np.nanmedian([r['ring40_s'] for r in rs]):.2f} s, len med {np.median([r['seconds'] for r in rs]):.1f} s,"
              f" cents med {np.median(cs) if len(cs) else float('nan'):+.1f} spread(sd) {cs.std() if len(cs) else 0:.1f} worst {cs[np.argmax(abs(cs))] if len(cs) else 0:+.1f}")
    bad_start = [r['file'] for r in rows if r['first_db'] > -40]
    bad_end = [f"{r['file']} ({r['end_db']:.0f})" for r in rows if r['end_db'] > -50]
    if bad_start:
        print(f"   starts above -40 dB of peak: {len(bad_start)}: {bad_start[:6]}")
    if bad_end:
        print(f"   ends above -50 dB of peak (no fade): {len(bad_end)}: {bad_end[:6]}")
    dc = max(abs(r['dc']) for r in rows)
    print(f"   worst DC {dc:.4f} of peak; onset median {np.median([r['onset_ms'] for r in rows]):.0f} ms")


def set_shift(s):
    """One shift for the whole set: the octave most of its files' fundamentals stand out in."""
    from collections import Counter
    votes = Counter()
    for p, n, L, t in s['files']:
        x, sr, _ = read(p, s.get('pair', False))
        m = x.mean(axis=1)
        votes[octave(m, sr, onset_of(m, float(np.abs(x).max())), n)] += 1
    print(f"   octave votes {dict(votes)}")
    return votes.most_common(1)[0][0]


def main(which):
    S = sets()
    os.makedirs(os.path.join(WORK, 'meas'), exist_ok=True)
    for name, s in S.items():
        if which and name not in which:
            continue
        if not s['files']:
            print(f'{name}: no files')
            continue
        if s.get('shift', None) is None:
            s['shift'] = set_shift(s)
        rows = [measure(p, n, L, t, s['pitch'], s['shift'], s.get('pair', False)) for p, n, L, t in s['files']]
        if not rows:
            print(f'{name}: no files')
            continue
        with open(os.path.join(WORK, 'meas', f'{name}.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        summary(name, rows)


if __name__ == '__main__':
    main(sys.argv[1:])
