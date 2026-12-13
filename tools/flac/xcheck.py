import sys, os, random, wave, numpy as np, soundfile as sf
F = "/home/jerry/m2-runs/launch/pop/flac"
random.seed(1); n = 0
for pack in ("guitars", "basses", "strings"):
    wavs = []
    for root, _, files in os.walk(f"{F}/src/{pack}/samples"):
        wavs += [os.path.join(root, f) for f in files if f.endswith(".wav")]
    for w in random.sample(wavs, 15):
        fl = w.replace(f"/src/{pack}/", f"/packs/{pack}/")[:-4] + ".flac"
        b = open(fl, "rb").read(42)
        assert b[:4] == b"fLaC" and b[4] & 0x7f == 0, fl
        si = int.from_bytes(b[8:42], "big") if False else b[8:42]
        bits = int.from_bytes(si[10:18], "big")
        rate = bits >> 44; ch = ((bits >> 41) & 7) + 1; bps = ((bits >> 36) & 31) + 1; total = bits & ((1 << 36) - 1)
        with wave.open(w) as r:
            raw = np.frombuffer(r.readframes(r.getnframes()), "<i2").reshape(-1, r.getnchannels())
            assert (rate, ch, bps, total) == (r.getframerate(), r.getnchannels(), 8 * r.getsampwidth(), r.getnframes()), (fl, rate, ch, bps, total)
        d, _ = sf.read(fl, dtype="int16", always_2d=True)
        assert np.array_equal(d, raw), fl
        n += 1
print(n, "files: the FLAC's STREAMINFO says the WAV's rate, channels, bits and length, and its samples are the WAV's bytes")
