import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from analyze import *
from scipy.signal import find_peaks
t0, t1 = float(sys.argv[1]), float(sys.argv[2])
for p in sys.argv[3:]:
    x, sr = load(p)
    s0 = onset(x, sr)
    mag, df = spectrum(x, sr, s0 + int(t0*sr), min(len(x), s0 + int(t1*sr)))
    lo = int(40/df); hi = int(5000/df)
    pk, _ = find_peaks(mag[lo:hi], distance=int(8/df))
    pk = pk + lo
    top = pk[np.argsort(mag[pk])[::-1][:8]]
    print(os.path.basename(p), " ".join(f"{k*df:.1f}Hz({69+12*math.log2(k*df/440):.2f},{20*math.log10(mag[k]/mag[top[0]]):.0f}dB)" for k in sorted(top)))
