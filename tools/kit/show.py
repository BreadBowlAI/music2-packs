"""Show one key's regions per mic: python -I show.py <flat.json> <key> [label] [seq]"""
import json, sys
MIC = {'41': 'DI', '42': 'OH', '43': 'CR', '44': 'FR', '45': 'MS', '46': 'CH'}
SUB = {'20': 'kickIn', '21': 'kickSub', '22': 'top1', '23': 'top2', '24': 'bot', '25': 't1', '26': 't2', '27': 't3',
       '28': 't4', '29': 't5', '30': 'hh', '31': 'rd'}
d = json.load(open(sys.argv[1]))
key = sys.argv[2]
lab = sys.argv[3] if len(sys.argv) > 3 else None
seq = sys.argv[4] if len(sys.argv) > 4 else '1'
for r in d['regions']:
    if r.get('key') != key or (lab and r.get('group_label') != lab) or r.get('seq_position', '1') != seq:
        continue
    if r.get('sw_last') == '13':
        continue
    locs = [k[4:] for k in r if k.startswith('locc') and k != 'locc4']
    mic = '+'.join(MIC.get(c, SUB.get(c, c)) for c in sorted(locs))
    vol = sum(float(r.get(k, 0)) for k in ('master_volume', 'group_volume', 'volume'))
    extra = {k: r[k] for k in ('tune', 'off_by', 'group', 'trigger', 'pan', 'width', 'position', 'offset', 'end', 'rt_decay', 'ampeg_release', 'off_mode', 'off_time', 'amp_veltrack', 'polyphony', 'note_polyphony', 'locc4', 'hicc4', 'xfin_locc4') if k in r}
    print(f"{r.get('group_label'):9s} {mic:12s} vel {r.get('lovel','1'):>3}-{r.get('hivel','127'):>3} seq {r.get('seq_position')} vol {vol:+5.1f} {r['sample']:45s} {extra}")
