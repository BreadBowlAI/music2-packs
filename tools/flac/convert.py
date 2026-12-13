# Makes a FLAC copy of a pack: every WAV becomes a FLAC of the same samples (same rate, channels and
# bits), every other file is copied as it is. Then each FLAC is read back and checked against its WAV,
# sample by sample, as integers.
# python -I convert.py <source pack> <new pack> <libFLAC level 0..8> <processes>
import os, sys, shutil, time
from multiprocessing import Pool
import numpy as np
import soundfile as sf

SUB = {"PCM_16": ("PCM_16", "int16"), "PCM_24": ("PCM_24", "int32"), "PCM_S8": ("PCM_S8", "int16"), "PCM_U8": ("PCM_S8", "int16")}


def one(job):
    src, dst, level = job
    info = sf.info(src)
    if info.subtype not in SUB:
        raise SystemExit(f"{src}: {info.subtype} has no lossless FLAC")
    sub, dtype = SUB[info.subtype]
    data, rate = sf.read(src, dtype=dtype, always_2d=True)
    sf.write(dst, data, rate, format="FLAC", subtype=sub, compression_level=level / 8)
    back, rate2 = sf.read(dst, dtype=dtype, always_2d=True)
    i2 = sf.info(dst)
    ok = (rate2 == rate and back.shape == data.shape and np.array_equal(back, data)
          and i2.subtype == info.subtype and i2.frames == info.frames and i2.channels == info.channels)
    if not ok:
        raise SystemExit(f"{dst}: not the same samples as {src}")
    return os.path.getsize(src), os.path.getsize(dst)


def main():
    src, dst, level, procs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    if os.path.exists(dst):
        raise SystemExit(f"{dst} is there already")
    jobs = []
    for root, _, files in os.walk(src):
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for fn in files:
            s = os.path.join(root, fn)
            if fn.lower().endswith(".wav"):
                jobs.append((s, os.path.join(dst, rel, fn[:-4] + ".flac"), level))
            elif fn != "m2pack.json":  # m2 pack build writes the new one
                shutil.copyfile(s, os.path.join(dst, rel, fn))
    t = time.time()
    with Pool(procs) as p:
        sizes = p.map(one, sorted(jobs), chunksize=4)
    w = sum(a for a, _ in sizes); f = sum(b for _, b in sizes)
    print(f"{len(jobs)} WAVs, {w} bytes -> FLAC {f} bytes ({100 * f / w:.1f}%), level {level}, {time.time() - t:.1f} s, every one the same samples")


if __name__ == "__main__":
    main()
