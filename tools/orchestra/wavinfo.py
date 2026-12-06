"""Read a WAV's header chunks: format, length, and the smpl chunk's loops and root note."""
import struct


def chunks(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError(f"{path}: not a RIFF WAVE")
    pos = 12
    out = {}
    while pos + 8 <= len(data):
        cid = data[pos:pos + 4]
        size = struct.unpack("<I", data[pos + 4:pos + 8])[0]
        out.setdefault(cid, data[pos + 8:pos + 8 + size])
        pos += 8 + size + (size & 1)
    return out


def info(path):
    c = chunks(path)
    fmt = c[b"fmt "]
    tag, ch, rate, _, align, bits = struct.unpack("<HHIIHH", fmt[:16])
    frames = len(c.get(b"data", b"")) // align if align else 0
    res = {"format": tag, "channels": ch, "rate": rate, "bits": bits, "frames": frames,
           "loops": [], "root": None, "fraction": 0}
    s = c.get(b"smpl")
    if s and len(s) >= 36:
        (_, _, _, root, frac, _, _, nloops, _) = struct.unpack("<9I", s[:36])
        res["root"] = root
        res["fraction"] = frac
        for i in range(nloops):
            o = 36 + 24 * i
            if o + 24 > len(s):
                break
            _, typ, start, end, _, count = struct.unpack("<6I", s[o:o + 24])
            res["loops"].append((typ, start, end, count))
    return res


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        print(p, info(p))
