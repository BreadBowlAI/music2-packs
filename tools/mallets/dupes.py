"""Each instrument once: list every instrument of the packs (pack, id, label, category) and flag a kind of
instrument that two packs both hold (labels without their way of playing, synonyms folded together).

    python -I dupes.py <pack folder> ...
"""
import collections, os, re, sys

SYN = {'chimes': 'tubular bells', 'vibes': 'vibraphone', 'tam-tam': 'gong', 'steel drum': 'steel pan',
       'double bass': 'bass (double/upright)', 'upright bass': 'bass (double/upright)', 'contrabass': 'bass (double/upright)'}


def kind(label):
    base = re.sub(r'\s*\(.*?\)', '', label).strip().lower()
    base = re.sub(r'^(solo|orchestral|concert)\s+', '', base)
    return SYN.get(base, base)


rows = []
for d in sys.argv[1:]:
    pack = os.path.basename(d.rstrip('/'))
    for f in sorted(os.listdir(os.path.join(d, 'instruments'))):
        t = open(os.path.join(d, 'instruments', f)).read()
        label = re.search(r'^label = "(.*)"$', t, re.M).group(1)
        cat = re.search(r'^category = "(.*)"$', t, re.M).group(1)
        rows.append((pack, f[:-5], label, cat))
by = collections.defaultdict(set)
for pack, iid, label, cat in rows:
    by[kind(label)].add(pack)
print(f"{len(rows)} instruments in {len(sys.argv) - 1} packs")
for pack in dict.fromkeys(r[0] for r in rows):
    print(f"  {pack}: " + ', '.join(f"{l}" for p, i, l, c in rows if p == pack))
twice = {k: v for k, v in by.items() if len(v) > 1}
print('kinds held by more than one pack: ' + ('none' if not twice else '; '.join(f"{k} in {sorted(v)}" for k, v in sorted(twice.items()))))
