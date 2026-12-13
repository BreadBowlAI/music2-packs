"""Per mic of one hit: channels, peak, delay and polarity against the overheads, L/R balance.
python -I probe.py <src key> <label> [layer index] [take]"""
import sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, correlate
sys.path.insert(0, __import__('os').path.dirname(__file__))
import src

key, label = sys.argv[1], sys.argv[2]
li = int(sys.argv[3]) if len(sys.argv) > 3 else -1
take = int(sys.argv[4]) if len(sys.argv) > 4 else 1
p = src.piece(key, label)
lay = list(p)[li]
mics = p[lay][take]
sos = butter(4, [150, 4000], 'bandpass', fs=44100, output='sos')
data = {}
for mic, f, g, pan, tune in mics:
    x, sr = sf.read(f, always_2d=True)
    data[mic] = (x, g, pan)
ref = data['OH'][0].mean(axis=1)
refb = sosfiltfilt(sos, ref)[:4410]
print(f'piece {key} {label} layer {lay} take {take}')
for mic, (x, g, pan) in data.items():
    m = x.mean(axis=1)
    mb = sosfiltfilt(sos, m)[:4410]
    c = correlate(refb, mb, mode='full')
    lags = np.arange(-len(mb) + 1, len(refb))
    sel = np.abs(lags) < 600
    i = np.argmax(np.abs(c[sel]))
    lag = lags[sel][i]
    sign = np.sign(c[sel][i])
    norm = np.sqrt((refb ** 2).sum() * (mb ** 2).sum()) + 1e-20
    pk = 20 * np.log10(np.abs(x).max())
    lr = ''
    if x.shape[1] == 2:
        lr = f'L-R {20*np.log10(np.sqrt((x[:,0]**2).mean())/np.sqrt((x[:,1]**2).mean())):+5.1f} dB  corrLR {np.corrcoef(x[:,0],x[:,1])[0,1]:+.2f}'
    on = int(np.argmax(np.abs(m) > np.abs(m).max() * 0.1))
    print(f'{mic:13s} ch {x.shape[1]} n {x.shape[0]:7d} peak {pk:6.1f} gain {g:+6.1f} pan {pan:+.2f} onset10% {on:5d}  OH-lag {lag:+4d} smp ({lag/44.1:+5.2f} ms) sign {sign:+.0f} corr {abs(c[sel][i])/norm:.2f}  {lr}')
