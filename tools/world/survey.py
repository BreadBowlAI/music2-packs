import sys, os, collections
import soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from wavlib import smpl_loops
root = sys.argv[1]
for d in sys.argv[2:]:
    base = os.path.join(root, d)
    files = []
    for dp, _, fs in os.walk(base):
        for f in fs:
            if f.lower().endswith('.wav'):
                files.append(os.path.join(dp, f))
    fmt = collections.Counter(); frames = 0; dec = 0; loops = 0; dur = []
    for p in files:
        i = sf.info(p)
        fmt[(i.samplerate, i.channels, i.subtype)] += 1
        frames += i.frames; dec += i.frames * i.channels * 4; dur.append(i.frames / i.samplerate)
        _, l = smpl_loops(p)
        loops += bool(l)
    dur.sort()
    md = dur[len(dur)//2] if dur else 0
    print(f"{d}: {len(files)} wavs, decoded {dec/1e6:.0f} MB, len median {md:.1f}s max {max(dur) if dur else 0:.1f}s, smpl loops {loops}, {dict(fmt)}")
