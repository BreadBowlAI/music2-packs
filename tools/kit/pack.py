"""Write the pack's instruments from the mixed hits: one for the whole kit, one for each part of it.

    python -I pack.py <stage> <pack folder> [level dB]

Velocity: every layer and every take of the source stays. The Sampler's velocity knob is 1 (a note's level
follows its velocity in a straight line); each layer's volume is set so that, where one layer meets the next,
the harder one starts STEP dB louder than the softer one ends (the layers' own loudness measured, the first
400 ms, K-weighted), and the hardest layer at velocity 1 plays as the source's own mix has it. So soft notes
are softer in tone and level, and no layer jumps out.
"""
import collections
import json
import math
import os
import shutil
import sys

STEP = {5: 2.0, 3: 2.5, 2: 3.0, 1: 0.0}
# the kit's balance as the source mixes it, but for pop the kick 3 dB up (it peaked 6 dB under the snare)
BALANCE = {'kick': 3.0}
EVEN = 0.6  # each take of a layer moved this much of the way to the layer's mean loudness: the takes still differ  # dB a layer starts above the one under it, by how many layers there are

# GM drum notes, and the extra hi-hat notes (where EZdrummer and Superior Drummer put them)
KEYMAP = [
    (36, 'kick'), (37, 'side-stick'), (38, 'snare'), (40, 'snare-2'),
    (42, 'hat-closed'), (44, 'hat-pedal'), (46, 'hat-open'), (22, 'hat-tight'), (23, 'hat-half'),
    (41, 'tom-5'), (43, 'tom-4'), (45, 'tom-3'), (47, 'tom-2'), (48, 'tom-1'), (50, 'tom-1'),
    (49, 'crash-1'), (57, 'crash-2'), (51, 'ride'), (53, 'ride-bell'),
]
CLOSES = {'hat-closed', 'hat-tight', 'hat-pedal'}   # a hit of these stops ...
OPENS = {'hat-open', 'hat-half'}                     # ... these, in 4 ms

INSTRUMENTS = {
    'kit': dict(label='Acoustic Kit', pieces=None, voices=64,
                description='A real drum kit, recorded in a studio with many microphones and mixed to stereo: kick, snare, hi-hat, five toms, two crashes and a ride, on the General MIDI drum notes',
                tags=['drums', 'acoustic', 'pop', 'rock']),
    'kick': dict(label='Acoustic Kick', pieces={'kick'}, voices=8,
                 description='The kit\'s kick drum (a 22-inch Yamaha), on C2 (36), for a track of its own',
                 tags=['drums', 'kick', 'acoustic']),
    'snare': dict(label='Acoustic Snare', pieces={'snare', 'snare-2', 'side-stick'}, voices=16,
                  description='The kit\'s snare on D2 (38), a side stick on C#2 (37) and a second snare on E2 (40), for a track of their own',
                  tags=['drums', 'snare', 'acoustic']),
    'hi-hat': dict(label='Acoustic Hi-Hat', pieces={'hat-closed', 'hat-pedal', 'hat-open', 'hat-tight', 'hat-half'}, voices=24,
                   description='The kit\'s hi-hat: closed on F#2 (42), foot on G#2 (44), open on A#2 (46), tight on A#0 (22), half open on B0 (23); a closed hat stops an open one',
                   tags=['drums', 'hat', 'acoustic']),
    'toms': dict(label='Acoustic Toms', pieces={'tom-1', 'tom-2', 'tom-3', 'tom-4', 'tom-5'}, voices=24,
                 description='The kit\'s five toms on the General MIDI tom notes, 41 to 50, for a track of their own',
                 tags=['drums', 'tom', 'acoustic']),
    'cymbals': dict(label='Acoustic Cymbals', pieces={'crash-1', 'crash-2', 'ride', 'ride-bell'}, voices=32,
                    description='The kit\'s two crashes (49, 57) and its ride (51, its bell 53), for a track of their own',
                    tags=['drums', 'cymbal', 'acoustic']),
}

def plan(hits):
    """Each piece's layers: velocity range, takes, and the volume each layer gets."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for h in hits.values():
        by[h['piece']][h['layer']].append(h)
    out = {}
    for piece, layers in by.items():
        ls = sorted(layers)
        loud = {l: 10 * math.log10(sum(10 ** (h['loud'] / 10) for h in layers[l]) / len(layers[l])) for l in ls}
        vel = {l: layers[l][0]['vel'] for l in ls}
        vol = {ls[-1]: BALANCE.get(piece, 0.0)}
        step = STEP[len(ls)]
        for a, b in zip(reversed(ls[:-1]), reversed(ls[1:])):
            lo_b, hi_a = vel[b][0], vel[a][1]
            # level(v) = loud + vol + 20 log10(v / 127): the step where a ends and b starts is `step`
            vol[a] = loud[b] + vol[b] + 20 * math.log10(lo_b / hi_a) - loud[a] - step
        out[piece] = {'layers': {l: {'vel': vel[l], 'loud': round(loud[l], 2), 'volume': round(vol[l], 1),
                                     'takes': sorted((h['take'], h['file'], round(vol[l] - EVEN * (h['loud'] - loud[l]), 1))
                                                     for h in layers[l])} for l in ls}}
    return out


def toml(iid, spec, pl, level):
    keys = [(k, p) for k, p in KEYMAP if spec['pieces'] is None or p in spec['pieces']]
    pieces = {p for _, p in keys}
    choke = bool(pieces & CLOSES) and bool(pieces & OPENS)
    lines = [
        '# Written by tools/pack.py from the mixed recordings of Wilkinson Audio\'s Naked Drums (CC BY 4.0).',
        '# Every velocity layer and every take (round robin) of the source is kept; turns = "key", so each drum',
        '# takes its own turns. Layer volumes: each layer starts 2 to 2.5 dB above where the one under it ends;',
        '# within a layer each take is moved 60 % of the way to the layer\'s mean loudness, so takes still differ a little.',
        '# level: a 16-bar pop groove plays with its peaks under -3 dBFS (at about -25 LUFS: drums peak high, so the',
        '# peak rule, not the other packs\' -22 LUFS, sets it). Every instrument here has the same level and volumes.',
        f'label = "{spec["label"]}"',
        'category = "Drums"',
        f'description = "{spec["description"]}"',
        'tags = [' + ', '.join(f'"{t}"' for t in spec['tags']) + ']',
        'engine = "std:sampler"',
        'mode = "oneshot"',
        f'level = {level:g}',
        'velocity = 1',
        f'voices = {spec["voices"]}',
        'turns = "key"',
    ]
    for k, p in keys:
        lines.append('')
        lines.append(f'# {k}: {p}')
        for l, L in pl[p]['layers'].items():
            n = len(L['takes'])
            for take, f, v in L['takes']:
                lines += ['', '[[region]]', f'file = "{f}"', f'root = {k}', f'keys = [{k}, {k}]',
                          f'velocity = [{L["vel"][0]}, {L["vel"][1]}]']
                if n > 1:
                    lines.append(f'round_robin = [{take}, {n}]')
                if v:
                    lines.append(f'volume = {v:g}')
                if choke and p in CLOSES:
                    lines.append('group = 1')
                if choke and p in OPENS:
                    lines.append('off_by = 1')
    return '\n'.join(lines) + '\n'


def main(stage, pack, level):
    hits = json.load(open(os.path.join(stage, 'hits.json')))['hits']
    pl = plan(hits)
    os.makedirs(os.path.join(pack, 'instruments'), exist_ok=True)
    for iid, spec in INSTRUMENTS.items():
        open(os.path.join(pack, 'instruments', f'{iid}.toml'), 'w').write(toml(iid, spec, pl, level))
    used = {f for P in pl.values() for L in P['layers'].values() for _, f, _ in L['takes']}
    dst = os.path.join(pack, 'samples')
    if os.path.exists(dst):
        shutil.rmtree(dst)
    for f in sorted(used):
        os.makedirs(os.path.dirname(os.path.join(pack, f)), exist_ok=True)
        shutil.copy2(os.path.join(stage, f), os.path.join(pack, f))
    json.dump(pl, open(os.path.join(stage, 'plan.json'), 'w'), indent=1)
    for p, P in sorted(pl.items()):
        print(f'{p:11s} ' + '  '.join(f'{L["vel"][0]:>3}-{L["vel"][1]:<3} loud {L["loud"]:6.1f} vol {L["volume"]:+5.1f}' for L in P['layers'].values()))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
