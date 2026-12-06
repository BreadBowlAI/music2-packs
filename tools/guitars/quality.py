"""Compare candidate recordings: notes, range, noise floor under the peak, pitch spread."""
import sys, os, collections, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import wavlib, proc
from build import files, note_of, rr_of, vel_of
for folder in sys.argv[1:]:
    fs = files(folder)
    notes = collections.Counter(); floors = []; cents = []; peaks = []
    recs = []
    for p in fs:
        st = os.path.splitext(os.path.basename(p))[0]
        n = note_of(st)
        if n is None or 'rel' in st.lower(): continue
        recs.append((p, n))
    # octave
    votes = collections.Counter()
    for p, n in recs[::3]:
        x, sr = proc.read(p); k = wavlib.octave_of(x, sr, n)
        if k is not None: votes[k] += 1
    sh = votes.most_common(1)[0][0] if votes else 0
    for p, n in recs:
        x, sr = proc.read(p); m = x.mean(axis=1)
        pk = np.abs(m).max(); fl = proc.noise_floor(m, sr)
        floors.append(proc.db(fl / pk)); peaks.append(proc.db(pk))
        f = wavlib.measure_pitch(x, sr, wavlib.hz(n + sh))
        if f: cents.append(wavlib.cents(f, wavlib.hz(n + sh)))
        notes[n + sh] += 1
    ns = sorted(notes)
    c = np.array(cents)
    print(f"{folder.split('/')[-1]}: {len(recs)} recs, {len(ns)} notes {ns[0]}-{ns[-1]}, shift {sh} votes {dict(votes)}, "
          f"floor median {np.median(floors):.0f} dB, peak median {np.median(peaks):.1f}, cents median {np.median(c):+.1f} sd {c.std():.1f} worst {c[np.argmax(abs(c))]:+.0f}")
