"""The recordings of the second round's guitars, basses and sitar: each source's files with the note they
sound (MIDI, C4 = 60), their layer (1 = softest), take, trigger and string, read from the file names.
Names an octave above scientific pitch (Black And Blue Basses, Sneakybass, ganjo: sources.md) are
moved down here, so every `note` is the sounding one."""
import os, re, glob

SRC = '/home/jerry/m2-runs/instruments/inst2/sources'
NOTE = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}

def midi(name, octave_shift=0):
    """'C#4', 'Cs4', 'eb1', 'Bb2', 'gb0' -> MIDI, scientific pitch (C4 = 60), moved by octave_shift octaves."""
    m = re.fullmatch(r'([A-Ga-g])(#|s|b)?(-?\d)', name)
    if not m:
        raise ValueError(name)
    n = NOTE[m.group(1).lower()] + {'#': 1, 's': 1, 'b': -1, None: 0}[m.group(2)]
    return 12 * (int(m.group(3)) + 1) + n + 12 * octave_shift

STRINGS = ['LowE', 'A', 'D', 'G', 'B', 'HighE']
OPEN = {'LowE': 40, 'A': 45, 'D': 50, 'G': 55, 'B': 59, 'HighE': 64}

def meta(kind):
    """Meta Steel or Nylon Guitar: every string, note and layer."""
    base = os.path.join(SRC, f'meta-{kind}-guitar', 'x')
    pre = 'INSGuitarSteel' if kind == 'steel' else 'INSGuitarNylon'
    out = []
    for p in sorted(glob.glob(os.path.join(base, pre + '_*.wav'))):
        m = re.fullmatch(pre + r'_String(\w+?)_Vel0(\d)(?:Finger|Pick)?_(\w+?)_(\d\d)\.wav', os.path.basename(p))
        if not m:
            raise ValueError(p)
        out.append(dict(src=p, string=m.group(1), layer=int(m.group(2)), note=midi(m.group(3)), rr=int(m.group(4)),
                        trigger='attack'))
    return out

def fsbs(which='clean'):
    d = glob.glob(os.path.join(SRC, f'freepats-fsbs-{which}', 'x', '*', 'samples', 'bridge'))[0]
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*.flac'))):
        m = re.fullmatch(r'([A-G]#?\d)_s(\d)_(soft_)?(\d\d)\.flac', os.path.basename(p))
        if not m:
            raise ValueError(p)
        out.append(dict(src=p, note=midi(m.group(1)), string=int(m.group(2)), layer=1 if m.group(3) else 2,
                        rr=int(m.group(4)), trigger='attack'))
    return out

def ganjo():
    d = os.path.join(SRC, 'ganjo', 'x', 'ganjo', 'Common')
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*.wav'))):
        m = re.fullmatch(r'Banjo_Common - ([A-G]#?\d)(?:_(\d+))?\.wav', os.path.basename(p))
        if not m:
            raise ValueError(p)
        out.append(dict(src=p, note=midi(m.group(1), -1), layer=1, rr=int(m.group(2) or 1), trigger='attack'))
    return out

def ukulele():
    d = glob.glob(os.path.join(SRC, 'freepats-ukulele', 'x', '*', 'samples'))[0]
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*.flac'))):
        st = os.path.splitext(os.path.basename(p))[0]
        if not re.fullmatch(r'[A-G]#?\d', st):
            continue
        out.append(dict(src=p, note=midi(st), layer=1, rr=1, trigger='attack'))
    return out

BB = os.path.join(SRC, 'karoryfer-black-and-blue-basses', 'x', 'Samples')

def blackandblue(bass, art='reg'):
    """darkblack (fingers: p mp mf f) or babyblue (pick: f ff); art 'reg' plucks or 'rel' releases."""
    layers = {'darkblack': ['p', 'mp', 'mf', 'f'], 'babyblue': ['f', 'ff']}[bass]
    out = []
    for p in sorted(glob.glob(os.path.join(BB, bass, art, '*.wav'))):
        m = re.fullmatch(bass + r'_([a-g]b?\d)_(\w+?)_rr(\d)\.wav', os.path.basename(p))
        if not m:
            raise ValueError(p)
        trig = 'release' if m.group(2) == 'rel' else 'attack'
        out.append(dict(src=p, note=midi(m.group(1), -1), layer=1 if trig == 'release' else layers.index(m.group(2)) + 1,
                        rr=int(m.group(3)), trigger=trig))
    return out

FB = os.path.join(SRC, 'karoryfer-fashionbass', 'x', 'Fashionbass')

def fashionbass():
    layers = ['pp', 'p', 'mf', 'f', 'ff']
    out = []
    for p in sorted(glob.glob(os.path.join(FB, 'notes', '*.wav'))):
        m = re.fullmatch(r'([a-g]b?\d)_(\w+?)_rr(\d)\.wav', os.path.basename(p))
        out.append(dict(src=p, note=midi(m.group(1)), layer=layers.index(m.group(2)) + 1, rr=int(m.group(3)), trigger='attack'))
    for p in sorted(glob.glob(os.path.join(FB, 'release', '*.wav'))):
        m = re.fullmatch(r'([a-g]b?\d)_release_rr(\d)\.wav', os.path.basename(p))
        out.append(dict(src=p, note=midi(m.group(1)), layer=1, rr=int(m.group(2)), trigger='release'))
    return out

def meatbass():
    d = os.path.join(SRC, 'karoryfer-meatbass', 'x', 'Meatbass', 'Samples', 'pizz')
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*_vl*.wav'))):
        m = re.fullmatch(r'([a-g]b?\d)_vl(\d)_rr(\d)\.wav', os.path.basename(p))
        out.append(dict(src=p, note=midi(m.group(1)), layer=int(m.group(2)), rr=int(m.group(3)), trigger='attack'))
    return out

def sneakybass(art='pluck'):
    d = os.path.join(SRC, 'karoryfer-sneakybass', 'x', 'Sneakybass', 'Samples', art)
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*.wav'))):
        m = re.fullmatch(r'sneakybass_([a-g]b?\d)_' + art + r'_rr(\d)\.wav', os.path.basename(p))
        if not m:
            continue
        out.append(dict(src=p, note=midi(m.group(1), -1), layer=1, rr=int(m.group(2)), trigger='attack'))
    return out

SITAR = os.path.join(SRC, 'discord-sfz-gm-bank', 'x', 'Discord-SFZ-GM-Bank-7a9c478fe331f94f246d33332f0adedb25bbbe27',
                     'Discord GM', 'Melodic', '105-Sitar')

def sitar():
    white = [n for n in range(36, 80) if n % 12 in (0, 2, 4, 5, 7, 9, 11)]
    out = []
    for i in range(1, 27):
        out.append(dict(src=os.path.join(SITAR, f'Str{i:02d}.flac'), note=white[i - 1], layer=1, rr=1, trigger='attack'))
    return out
