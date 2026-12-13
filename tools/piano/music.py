"""The two proof renders, written as a pianist would play them (humanised timing and velocity),
as music2 songs: songs/ballad (a soft pop ballad, ~30 s, E-flat major, 72 BPM easing to 64 at the
end; left-hand bass and spread chords held as the pedal would hold them, a right-hand melody) and
songs/pop (bright eighth-note pop chords, ~20 s, G major, 100 BPM).
python -I music.py <work folder> [grand|upright] [verb|dry]"""
import json, os, random, subprocess, sys
W = sys.argv[1]
INST = sys.argv[2] if len(sys.argv) > 2 else 'grand'
FX = sys.argv[3] if len(sys.argv) > 3 else 'verb'
rnd = random.Random(2026)

def ms_to_beats(ms, bpm):
    return ms / 1000 * bpm / 60

def human(notes, bpm, t_sd_ms=7.0, v_sd=0.03):
    out = []
    for p, s, l, v, *lead in notes:
        dt = ms_to_beats(rnd.gauss(0, t_sd_ms) - (lead[0] if lead else 0.0), bpm)
        s2 = max(0.0, s + dt)
        v2 = min(1.0, max(0.08, v + rnd.gauss(0, v_sd)))
        out.append([p, round(s2, 4), round(max(0.05, l - dt + ms_to_beats(rnd.gauss(0, 5), bpm)), 4), round(v2, 3)])
    return out

def ballad():
    bpm = 72
    PED = ms_to_beats(60, bpm)       # the pedal comes up just after the next bass note: old notes end then
    # (chord, LH voicing low to high) a bar each; the LH plays bass, fifth, octave, tenth, fifth (spread)
    bars = [('Eb', [39, 46, 51, 55, 58]), ('Bb/D', [38, 46, 50, 53, 58]), ('Cm', [36, 43, 48, 51, 55]),
            ('Ab', [32, 39, 44, 48, 51]), ('Eb/G', [43, 46, 51, 55, 58]), ('Ab', [32, 39, 44, 48, 51]),
            ('Bbsus', [34, 41, 46, 51, 53])]
    # phrase dynamics: rising to bar 5-6, falling to the end
    shape = [0.92, 0.95, 1.0, 1.02, 1.1, 1.12, 1.02, 0.9]
    lh = []
    for i, (name, v) in enumerate(bars):
        b0 = i * 4
        end = b0 + 4 + PED
        pat = [(0, v[0], 0.46), (0.5, v[1], 0.34), (1.0, v[2], 0.36), (1.5, v[3], 0.38), (2.5, v[4], 0.33), (3.0, v[2], 0.3)]
        if name == 'Bbsus':      # the suspension resolves on beat 3: D for E-flat
            pat = [(0, v[0], 0.46), (0.5, v[1], 0.34), (1.0, v[2], 0.36), (1.5, v[3], 0.38), (2.5, 50, 0.36), (3.0, 53, 0.32)]
        for off, p, vel in pat:
            l = end - (b0 + off)
            if name == 'Bbsus' and p == 51:
                l = 2.5 - off + 0.02          # E-flat lets go as D comes in
            lh.append([p, b0 + off, l, vel * shape[i]])
    # the last bar: E-flat, rolled from the bass up (both hands), let ring
    b0 = 28
    roll = [(27, 0.0, 0.42), (39, 0.0, 0.42), (46, 0.12, 0.34), (51, 0.24, 0.34), (55, 0.36, 0.36), (58, 0.5, 0.32)]
    for p, off, vel in roll:
        lh.append([p, b0 + off, 6.0 - off, vel * shape[7]])
    mel = [  # pitch, start beat, length, velocity
        (79, 0, 1.5, .52), (77, 1.5, .5, .44), (75, 2, 1, .47), (70, 3, 1, .42),
        (72, 4, 1, .46), (74, 5, 1, .48), (77, 6, 1.5, .52), (75, 7.5, .5, .43),
        (75, 8, 1.5, .5), (74, 9.5, .5, .42), (72, 10, 1, .46), (67, 11, 1, .4),
        (68, 12, 1, .44), (72, 13, 1, .47), (75, 14, 2, .5),
        (79, 16, 1.5, .56), (80, 17.5, .5, .5), (82, 18, 1, .58), (79, 19, 1, .5),
        (80, 20, 1, .54), (79, 21, .5, .48), (77, 21.5, .5, .46), (75, 22, 1, .5), (72, 23, 1, .44),
        (74, 24, 1, .47), (75, 25, 1, .48), (77, 26, 1.5, .5), (74, 27.5, .5, .42),
        (75, 28.6, 5.4, .46)]
    rh = []
    for p, s, l, v in mel:
        bar = int(s // 4)
        rh.append([p, s, l + 0.04, v * shape[min(bar, 7)], 12.0])   # the melody leads by ~12 ms
    # a soft inner voice under the melody on some downbeats (a third or sixth below), held the beat
    for s, p, l in ((0, 75, 2.0), (8, 67, 2.0), (16, 75, 2.0), (20, 72, 2.0), (28.6, 67, 5.4), (28.6, 70, 5.4)):
        bar = int(s // 4)
        rh.append([p, s, l, 0.33 * shape[min(bar, 7)]])
    notes = human(lh, bpm) + human(rh, bpm)
    tempo = [{"beat": 0, "bpm": 72}, {"beat": 26, "bpm": 70}, {"beat": 27, "bpm": 67}, {"beat": 28, "bpm": 63}]
    return notes, tempo

def pop():
    bpm = 100
    G, D, Em, C = [62, 67, 71, 74], [62, 66, 69, 74], [64, 67, 71, 76], [64, 67, 72, 76]
    prog = [(G, 43), (D, 38), (Em, 40), (C, 36), (G, 43), (D, 38), (C, 36), (D, 38)]
    accent = [0.86, 0.68, 0.78, 0.72, 0.84, 0.68, 0.78, 0.74]
    rh, lh = [], []
    for i, (ch, root) in enumerate(prog):
        b0 = i * 2 * 2   # a bar is 4 beats
        nxt = prog[i + 1][0] if i + 1 < len(prog) else G
        push = i in (1, 3, 5)           # the last eighth anticipates the next chord, tied over the bar line
        for k in range(8):
            s = b0 + k * 0.5
            if k == 0 and i in (2, 4, 6):
                continue                 # tied from the push before
            chord = nxt if (push and k == 7) else ch
            l = 0.36 if not (push and k == 7) else 0.9
            v = accent[k] + (0.06 if push and k == 7 else 0)
            for j, p in enumerate(chord):
                lead = 4.0 if j == len(chord) - 1 else 0.0      # the top note a hair early
                rh.append([p, s + ms_to_beats(rnd.uniform(0, 6), bpm), l, v - 0.04 * (j < len(chord) - 1), lead])
        # LH: root octave on 1 (held), the root again on the and-of-2, octave on 3, a pickup on 4
        lh += [[root, b0, 1.4, 0.8], [root + 12, b0, 1.4, 0.72], [root, b0 + 1.5, 0.45, 0.66],
               [root, b0 + 2, 1.4, 0.76], [root + 12, b0 + 2, 1.4, 0.68], [root + 7, b0 + 3.5, 0.45, 0.6]]
    # the end: G on the next downbeat, let ring
    end = 32
    for p in [43, 55, 62, 67, 71, 74, 79]:
        lh.append([p, end, 3.0, 0.82 if p >= 62 else 0.86])
    notes = human(rh, bpm, 5.0, 0.025) + human(lh, bpm, 6.0, 0.025)
    return notes, [{"beat": 0, "bpm": 100}]

def restrike(notes):
    """A key struck again ends the note still held on it, as a piano's does (and as music2's pedal
    would): the earlier note ends 10 ms before the new one."""
    notes = sorted(notes, key=lambda n: (n[1], n[0]))
    last = {}
    for n in notes:
        q = last.get(n[0])
        if q is not None and q[1] + q[2] > n[1]:
            q[2] = round(max(0.05, n[1] - q[1] - 0.012), 4)
        last[n[0]] = n
    return notes

def write(name, notes, tempo, fader=0):
    notes = restrike(notes)
    song = os.path.join(W, 'songs', name)
    pack, fn, ver = ('@m2/grand-piano', 'grandPiano', '0.2') if INST == 'grand' else ('@m2/classic-keys', 'uprightPiano', '0.1')
    import shutil
    shutil.rmtree(song, ignore_errors=True)
    os.makedirs(os.path.join(song, 'data', 'piano'))
    toml = ['[project]', f'name = "{name}"', 'format = 1', 'sample_rate = 48000', '', '[dependencies]',
            '"@m2/core" = "2"', 'std = "0.10"', '"@m2/effects" = "1"', f'"{pack}" = "{ver}"']
    open(os.path.join(song, 'music2.toml'), 'w').write('\n'.join(toml) + '\n')
    json.dump({"tempo": tempo, "meter": []}, open(os.path.join(song, 'data', 'arrangement.json'), 'w'))
    end = max(n[1] + n[2] for n in notes) + 4
    json.dump({"clips": [{"id": "c" + "".join(ch for ch in name if ch.isalnum())[:12], "start": 0.0, "length": float(round(end)),
                          "notes": [{"pitch": p, "start": s, "length": l, "velocity": v} for p, s, l, v in sorted(notes, key=lambda n: n[1])]}]},
              open(os.path.join(song, 'data', 'piano', 'notes.json'), 'w'))
    if FX == 'verb':
        ts = f'''// {name}: the grand piano, played as a pianist would (scratch, made by tools/music.py).
// A light room reverb, as a pop piano is heard; no master limiter, so the peaks are the piano's own.
// The piano's fader: {fader:+d} dB (the soft ballad brought up to a listening level).
import {{ bus, hz, song, track }} from "@m2/core";
import {{ mixer }} from "std/mix";
import {{ highpass }} from "std/filter";
import {{ reverb }} from "@m2/effects";
import {{ {fn} }} from "{pack}/instruments";

const piano = track("piano", {{ name: "Piano" }}, ({{ lane }}) => {fn}(lane.notes("notes")));
const verb = bus("verb", {{ name: "Reverb" }}, ({{ input }}) => reverb(highpass(input, hz(200)), {{ size: 0.5, damping: 0.55, mix: 1 }}));

export default song(() => mixer({{ piano: {{ in: piano.out, db: {fader}, sends: {{ verb: -16 }} }}, verb: verb.out }}));
'''
    else:
        ts = f'''// {name}: the grand piano, dry (scratch, made by tools/music.py).
import {{ song, track }} from "@m2/core";
import {{ mixer }} from "std/mix";
import {{ {fn} }} from "{pack}/instruments";

const piano = track("piano", {{ name: "Piano" }}, ({{ lane }}) => {fn}(lane.notes("notes")));

export default song(() => mixer({{ piano: piano.out }}));
'''
    open(os.path.join(song, 'song.ts'), 'w').write(ts)
    print('wrote', song, len(notes), 'notes, ends at beat', round(end, 1))

suffix = ('' if INST == 'grand' else '-upright') + ('' if FX == 'verb' else '-dry')
n, t = ballad(); write('ballad' + suffix, n, t, 8 if FX == 'verb' else 0)
n, t = pop(); write('pop' + suffix, n, t)
