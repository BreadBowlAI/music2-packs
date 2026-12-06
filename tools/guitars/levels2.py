"""Match a pack's instruments' levels from its demo song: each track to -22 LUFS (where the grand piano
and @m2/synths' keys and pluck sit for the same phrase), its peak at most -3 dBFS. Writes the level
into levels.json (read by build.py's install) and into the pack's toml.

    python -I levels.py <specs module>
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rec import load, WORK, PACKS, M2

TARGET, CEIL = -22.0, -3.0
LINE = "# level: so a short phrase plays at about -22 LUFS, as the grand piano and @m2/synths' keys do, peaks under -3 dBFS."

def main(mod):
    pack = mod.PACK
    song = os.path.join(WORK, 'songs', f'{pack}-demo')
    out = subprocess.run([M2, 'listen', song, '--json'], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    lv_path = os.path.join(HERE, 'levels.json')
    levels = json.load(open(lv_path)) if os.path.exists(lv_path) else {}
    for iid, t in d['tracks'].items():
        own = t['own']
        p = os.path.join(PACKS, pack, 'instruments', iid + '.toml')
        s = open(p).read()
        m = re.search(r'^level = (-?[\d.]+)$', s, re.M)
        old = float(m.group(1)) if m else 0.0
        adj = min(TARGET - own['lufs'], CEIL - own['true_peak'])
        new = max(-24.0, min(12.0, round((old + adj) * 2) / 2))
        levels[iid] = new
        if m:
            s = s.replace(m.group(0), f'level = {new:g}')
        else:
            s = re.sub(r'^(mode = .*)$', lambda mm: mm.group(1) + f'\nlevel = {new:g}', s, count=1, flags=re.M)
        if os.environ.get('DRY'):
            print(f"{iid:24s} lufs {own['lufs']:6.1f} true peak {own['true_peak']:5.1f}  level {old:g} (would be {new:g})")
            continue
        if 'level: so a short phrase' not in s:
            s = s.replace('\nlabel = ', '\n' + LINE + '\nlabel = ', 1)
        open(p, 'w').write(s)
        print(f"{iid:24s} lufs {own['lufs']:6.1f} true peak {own['true_peak']:5.1f}  level {old:g} -> {new:g}")
    json.dump(levels, open(lv_path, 'w'), indent=1, sort_keys=True)

if __name__ == '__main__':
    main(load(sys.argv[1]))
