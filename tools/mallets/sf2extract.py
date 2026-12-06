"""Write the samples of a SoundFont 2 file as WAVs, joining each left/right pair into one stereo file. Reads the
file as data only (its headers and 16/24-bit PCM); nothing in it runs. From research/sf2read.py.

    python -I sf2extract.py <file.sf2> <out folder>

Each sample is written as <name>.wav (the pair's name without its trailing L/R), 16-bit as the SF2 holds it.
"""
import os
import struct
import sys

import numpy as np
import soundfile as sf


def chunks(data, off, end):
    while off + 8 <= end:
        cid, size = struct.unpack('<4sI', data[off:off + 8])
        yield cid, off + 8, size
        off += 8 + size + (size & 1)


def read(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'RIFF' and data[8:12] == b'sfbk', 'not a SoundFont 2 file'
    smpl = sm24 = shdr = None
    for cid, off, size in chunks(data, 12, len(data)):
        if cid == b'LIST':
            for c2, o2, s2 in chunks(data, off + 4, off + size):
                if c2 == b'smpl':
                    smpl = (o2, s2)
                elif c2 == b'sm24':
                    sm24 = (o2, s2)
                elif c2 == b'shdr':
                    shdr = (o2, s2)
    pcm = np.frombuffer(data, dtype='<i2', count=smpl[1] // 2, offset=smpl[0]).astype(np.int32)
    heads = []
    o, s = shdr
    for i in range(s // 46 - 1):  # the last record is the terminal 'EOS'
        rec = data[o + 46 * i:o + 46 * (i + 1)]
        name = rec[:20].split(b'\0')[0].decode('latin-1')
        start, end, sl, el, rate = struct.unpack('<5I', rec[20:40])
        pitch, corr, link, typ = struct.unpack('<BbHH', rec[40:46])
        heads.append(dict(name=name, start=start, end=end, rate=rate, pitch=pitch, corr=corr, link=link, type=typ))
    return heads, pcm, bool(sm24)


def main(src, out):
    heads, pcm, has24 = read(src)
    assert not has24, 'a 24-bit SoundFont: extend this reader'
    os.makedirs(out, exist_ok=True)
    done = 0
    for h in heads:
        if h['type'] != 4:  # a left sample; its right one is `link`
            continue
        r = heads[h['link']]
        assert r['type'] == 2 and r['end'] - r['start'] == h['end'] - h['start'], h['name']
        L = pcm[h['start']:h['end']]
        R = pcm[r['start']:r['end']]
        x = np.stack([L, R], axis=1).astype(np.int16)
        name = h['name'][:-1] if h['name'].endswith('L') else h['name']
        name = name.strip().replace(' ', '_')
        sf.write(os.path.join(out, f'{name}.wav'), x, h['rate'], subtype='PCM_16')
        done += 1
    print(f'{done} stereo samples written to {out} (16-bit, {heads[0]["rate"]} Hz)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
