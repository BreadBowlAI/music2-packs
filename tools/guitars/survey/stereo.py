"""Per file: rate, channels, length, peak, L/R correlation and side/mid level (how wide the stereo is)."""
import sys, os, math, glob
import numpy as np, soundfile as sf
def db(x): return 20*math.log10(max(x,1e-12))
rows=[]
for p in sys.argv[1:]:
    x, sr = sf.read(p, always_2d=True)
    pk = np.abs(x).max()
    if x.shape[1] == 2:
        L, R = x[:,0], x[:,1]
        c = float(np.corrcoef(L, R)[0,1])
        mid = (L+R)/2; side = (L-R)/2
        sm = db(np.sqrt((side**2).mean())/max(np.sqrt((mid**2).mean()),1e-12))
        lr = db(np.sqrt((L**2).mean())/max(np.sqrt((R**2).mean()),1e-12))
    else:
        c, sm, lr = 1.0, -99, 0
    rows.append((os.path.basename(p), sr, x.shape[1], len(x)/sr, db(pk), c, sm, lr))
for r in rows[:6]:
    print('%-50s %d %d %.2fs peak %.1f corr %.2f side/mid %.1f dB L/R %.1f' % r)
a = np.array([r[3:] for r in rows])
print('n', len(rows), 'len mean %.2f median %.2f max %.2f' % (a[:,0].mean(), np.median(a[:,0]), a[:,0].max()), 'corr median %.2f min %.2f' % (np.median(a[:,2]), a[:,2].min()), 'side/mid median %.1f' % np.median(a[:,3]), 'L/R median %.1f' % np.median(a[:,4]))
