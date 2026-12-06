"""Plot a window of a WAV around given times (seconds): waveform, to look at a click."""
import sys
import numpy as np, soundfile as sf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
path, out = sys.argv[1], sys.argv[2]
times = [float(t) for t in sys.argv[3].split(',')]
w = float(sys.argv[4]) if len(sys.argv) > 4 else 0.02
x, sr = sf.read(path, always_2d=True)
fig, axs = plt.subplots(len(times), 1, figsize=(12, 2.2 * len(times)))
axs = np.atleast_1d(axs)
for ax, t in zip(axs, times):
    a, b = max(0, int((t - w) * sr)), int((t + w) * sr)
    tt = np.arange(a, b) / sr
    ax.plot(tt, x[a:b, 0], lw=0.6)
    if x.shape[1] > 1:
        ax.plot(tt, x[a:b, 1], lw=0.6, alpha=0.6)
    ax.axvline(t, color='r', lw=0.5)
    ax.set_title(f'{t:.3f} s', fontsize=8)
plt.tight_layout(); plt.savefig(out, dpi=80)
