"""The source: Naked Drums' regions grouped into pieces, mics, layers and takes, with each mic's gain and pan as
its default stereo SFZ ('Stereo/Naked Drums.sfz') plays it."""
import json, math, os, re
ROOT = '/home/jerry/m2-runs/launch/pop/sources/naked-drums/x/WilkinsonAudio.NakedDrums-master/Wilkinson Audio/Naked Drums'
SAMPLES = os.path.join(ROOT, 'Samples')
FLAT = '/home/jerry/m2-runs/launch/pop/kit/meta/naked-full.json'
MIC = {'41': 'DI', '42': 'OH', '43': 'CR', '44': 'FR', '45': 'MS', '46': 'CH'}
SUB = {'20': 'kick-in', '21': 'kick-sub', '22': 'snare-top1', '23': 'snare-top2', '24': 'snare-bottom', '25': 'tom', '26': 'tom',
       '27': 'tom', '28': 'tom', '29': 'tom', '30': 'hat', '31': 'ride'}
PANCC = {'32': 'kick', '33': 'snare', '34': 'tom1', '35': 'tom2', '36': 'tom3', '37': 'tom4', '38': 'tom5', '39': 'hat', '40': 'ride'}


def load():
    d = json.load(open(FLAT))
    ctl = d['control']
    hd = {k[len('set_hdcc'):]: float(v) for k, v in ctl.items() if k.startswith('set_hdcc')}
    return d['regions'], hd


def mic_of(r):
    locs = sorted(k[4:] for k in r if k.startswith('locc') and k != 'locc4')
    layer = [MIC[c] for c in locs if c in MIC][0]
    sub = [SUB[c] for c in locs if c in SUB]
    return layer if layer != 'DI' else sub[0]


def gain_db(r, hd):
    db = sum(float(r.get(k, 0)) for k in ('master_volume', 'group_volume', 'volume'))
    for k, v in r.items():
        m = re.fullmatch(r'amplitude_oncc(\d+)', k)
        if m and m.group(1) != '7':
            amp = float(v) / 100 * hd.get(m.group(1), 0.0)
            db += 20 * math.log10(max(amp, 1e-6))
    return db


def pan_of(r, hd):
    # pan_oncc N = 100 with curve 1 (bipolar): pan = 100 * (2 * cc - 1)
    for k, v in r.items():
        m = re.fullmatch(r'pan_oncc(\d+)', k)
        if m and m.group(1) in PANCC:
            return float(v) / 100 * (2 * hd.get(m.group(1), 0.5) - 1)
    return 0.0


def piece(key, label):
    """{(lo, hi): {take: [(mic, file, gain dB, pan -1..1, tune cents)]}} for a source key and articulation."""
    regions, hd = load()
    out = {}
    for r in regions:
        if r.get('key') != key or r.get('group_label') != label or r.get('sw_last') == '13':
            continue
        if r['sample'].startswith('*'):
            continue
        lay = (int(r.get('lovel', 1)), int(r.get('hivel', 127)))
        take = int(r.get('seq_position', 1))
        out.setdefault(lay, {}).setdefault(take, []).append(
            (mic_of(r), os.path.join(SAMPLES, r['sample']), round(gain_db(r, hd), 2), round(pan_of(r, hd), 3), float(r.get('tune', 0))))
    return dict(sorted(out.items()))
