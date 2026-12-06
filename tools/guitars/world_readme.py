"""Add the sitar to @m2/world's README.md and m2pkg.toml (the first round's pack, copied): its row in the table,
the totals, its credit, and what its import couldn't keep. Run again, it puts the same lines in the same places.

    python -I world_readme.py
"""
import json, os, re, sys
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rec import PACKS, STAGE, nname
from specs_world2 import SITAR

D = os.path.join(PACKS, 'world')
ORIGINAL = '/home/jerry/m2-runs/instruments/world/packs/world/README.md'

def sizes(toml):
    used = sorted(set(re.findall(r'^file = "(.*)"$', toml, re.M)))
    disk = sum(os.path.getsize(os.path.join(D, f)) for f in used)
    dec = sum(sf.info(os.path.join(D, f)).frames * sf.info(os.path.join(D, f)).channels * 4 for f in used)
    return used, disk, dec

def main():
    st = json.load(open(os.path.join(STAGE, 'sitar', 'stats.json')))
    t = open(os.path.join(D, 'instruments', 'sitar.toml')).read()
    used, disk, dec = sizes(t)
    row = (f"| Sitar | `sitar` | Discord SFZ GM Bank | 2 (the soft one the same recordings, darker) | 1 | "
           f"{nname(st['lo'])}–{nname(st['hi'])} | fades | {len(used)} | {disk / 1e6:.1f} MB | {dec / 1e6:.0f} MB |")
    # always from the first round's README, so running this again gives the same file
    r = open(ORIGINAL).read()
    r = r.replace('| Harmonica | `harmonica` |', row + '\n| Harmonica | `harmonica` |', 1)
    # totals: every instrument's files, once
    tot_disk = tot_dec = 0
    seen = set()
    for f in sorted(os.listdir(os.path.join(D, 'instruments'))):
        u, _, _ = sizes(open(os.path.join(D, 'instruments', f)).read())
        for p in u:
            if p not in seen:
                seen.add(p)
                tot_disk += os.path.getsize(os.path.join(D, p))
                tot_dec += sf.info(os.path.join(D, p)).frames * sf.info(os.path.join(D, p)).channels * 4
    r = re.sub(r'^\| \*\*All\*\* \|.*$', f"| **All** | | | | | | | | **{tot_disk / 1e6:.0f} MB** | **{tot_dec / 1e6:.0f} MB** |", r, count=1, flags=re.M)
    r = r.replace("from the Versilian Community Sample Library (CC0): thumb pianos, a balafon, a Vietnamese zither, harmonicas,",
                  "from the Versilian Community Sample Library and the Discord SFZ GM Bank (CC0): thumb pianos, a balafon, a Vietnamese zither, a sitar, harmonicas,")
    sit = ('## The sitar\n\nRecorded by Dr. Narayan Bhagawan Raikar, one note of each white key from C2 to G5; each black key plays the\n'
           'note above or below it, a semitone away. It was recorded at one dynamic, so a soft note (velocity under 0.51) plays\n'
           'the same recording through a gentle low-pass, as its own SFZ opened a filter with velocity; each recording was\n'
           'retuned to within a few cents (they were about 10 cents sharp) and its level evened out. Its sympathetic\n'
           'strings ring on 1.5 s after a key is let go.\n\n')
    assert "## The hand percussion kit's keys" in r
    r = r.replace("## The hand percussion kit's keys", sit + "## The hand percussion kit's keys", 1)
    old = 'Licence: CC0-1.0 (public domain), in `LICENSE`.'
    assert old in r
    r = r.replace(old, SITAR['credit'] + ' Cut, tuned and mapped for music2 with `m2 pack import-sfz`.\n\n'
                  'Licence: CC0-1.0 (public domain), in `LICENSE`: every recording here is CC0.', 1)
    old = '\n\n## What the import and the Sampler couldn\'t keep'
    assert old in r
    r = r.replace(old, "\n- The sitar's slides (`Ssld`, played legato from one note into the next): a Sampler plays each note on its own." + old, 1)
    r = r.rstrip('\n') + '\n' + ''.join(f"- Sitar: {l}\n" for l in st.get('import', []))
    open(os.path.join(D, 'README.md'), 'w').write(r)
    m = open(os.path.join(D, 'm2pkg.toml')).read()
    m = re.sub(r'^description = .*$', 'description = ' + json.dumps(
        "Kalimba, mbira, balafon, dan tranh, sitar, harmonicas, ocarina, didgeridoo, strumstick, folk harp, hand chimes, "
        "bowed psaltery and hand percussion, recorded (VCSL and the Discord SFZ GM Bank, CC0)"), m, count=1, flags=re.M)
    m = re.sub(r'^authors = .*$', 'authors = ["Versilian Studios (recordings)", "Dr. Narayan Bhagawan Raikar (sitar recordings)", "music2"]',
               m, count=1, flags=re.M)
    open(os.path.join(D, 'm2pkg.toml'), 'w').write(m)
    print(f"world: sitar {len(used)} recordings, {disk / 1e6:.1f} MB on disk, {dec / 1e6:.0f} MB in memory; pack {tot_disk / 1e6:.0f} MB, {tot_dec / 1e6:.0f} MB")

if __name__ == '__main__':
    main()
