"""Silent holes: for each instrument of a pack, the keys (within its lowest and highest region key) and velocities
that no attack region plays, so a note there is silence.

    python -I coverage.py <pack> [id ...]
"""
import os
import re
import sys

PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def note(n):
    return f'{NAMES[n % 12]}{n // 12 - 1}'


def holes(pack, iid):
    t = open(os.path.join(PACKS, pack, 'instruments', iid + '.toml')).read()
    regs = []
    for b in t.split('[[region]]')[1:]:
        if re.search(r'^trigger = "release"', b, re.M):
            continue
        k = re.search(r'^keys = \[(\d+), (\d+)\]', b, re.M)
        v = re.search(r'^velocity = \[(\d+), (\d+)\]', b, re.M)
        root = int(re.search(r'^root = (\d+)', b, re.M).group(1))
        lo, hi = (int(k.group(1)), int(k.group(2))) if k else (root, root)
        regs.append((lo, hi) + ((int(v.group(1)), int(v.group(2))) if v else (1, 127)))
    lo, hi = min(r[0] for r in regs), max(r[1] for r in regs)
    keys = sorted({k for r in regs for k in range(r[0], r[1] + 1)})
    out = {}
    for key in range(lo, hi + 1):
        if key not in keys:
            continue  # a kit's unused keys between its pieces
        miss = [v for v in range(1, 128) if not any(r[0] <= key <= r[1] and r[2] <= v <= r[3] for r in regs)]
        if miss:
            out[key] = (miss[0], miss[-1], len(miss))
    return out


if __name__ == '__main__':
  for iid in (sys.argv[2:] or sorted(f[:-5] for f in os.listdir(os.path.join(PACKS, sys.argv[1], 'instruments')))):
    h = holes(sys.argv[1], iid)
    print(f"{iid:22s} " + ('no holes' if not h else f"{len(h)} keys with silent velocities: " +
                            ', '.join(f"{note(k)} at {a}-{b}" for k, (a, b, n) in sorted(h.items())[:8]) + (' ...' if len(h) > 8 else '')))
