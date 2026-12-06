"""Match instruments' levels from their pack's demo song, as the first round's levels.py did: each track to -22 LUFS
(where the grand piano and @m2/synths' keys sit for the same phrase), its true peak at most -3 dBFS. Writes the
level into levels.json (build.py's install reads it) and into the pack's toml. --check only says.

    python -I levels.py <pack> [--check] [id ...]
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
PACKS = '/home/jerry/m2-runs/instruments/inst2/packs'
M2 = os.environ.get('M2', '/home/jerry/m2-runs/instruments/inst2/bin/m2')
TARGET, CEIL = -22.0, -3.0


def main(pack, check, ids):
    song = os.path.join(WORK, 'songs', f'{pack}-demo')
    out = subprocess.run([M2, 'listen', song, '--json'], capture_output=True, text=True, check=True, timeout=1200).stdout
    d = json.loads(out)
    lv_path = os.path.join(HERE, 'levels.json')
    levels = json.load(open(lv_path)) if os.path.exists(lv_path) else {}
    for iid, t in sorted(d['tracks'].items()):
        if ids and iid not in ids:
            continue
        own = t['own']
        p = os.path.join(PACKS, pack, 'instruments', iid + '.toml')
        s = open(p).read()
        m = re.search(r'^level = (-?[\d.]+)$', s, re.M)
        old = float(m.group(1)) if m else 0.0
        adj = min(TARGET - own['lufs'], CEIL - own['true_peak'])
        new = max(-24.0, min(12.0, round((old + adj) * 2) / 2))
        print(f"{iid:20s} lufs {own['lufs']:6.1f} true peak {own['true_peak']:5.1f}  level {old:g}"
              + ('' if check else f" -> {new:g}") + f"  (would move {adj:+.1f} dB)")
        if check:
            continue
        levels[iid] = new
        if m:
            s = s.replace(m.group(0), f'level = {new:g}')
        else:
            s = re.sub(r'^(mode = .*)$', lambda mm: mm.group(1) + f'\nlevel = {new:g}', s, count=1, flags=re.M)
        open(p, 'w').write(s)
    if not check:
        json.dump(levels, open(lv_path, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    args = sys.argv[2:]
    main(sys.argv[1], '--check' in args, [a for a in args if a != '--check'])
