"""Tags from the registry's word list only (registry/tags.txt): each of ours to its nearest word, or none."""
MAP = {
    'sustained': 'pad', 'plucked': 'pluck', 'orchestra': 'orchestral', 'jazz': 'jazz', 'woodwind': 'woodwind',
    'mallet': 'perc', 'guitar': 'guitar', 'folk': 'acoustic', 'bell': 'bells', 'bells': 'bells', 'wood': 'warm',
    'saxophone': 'woodwind', 'sax': 'woodwind', 'organ': 'organ', 'keys': 'keys', 'church': 'classical',
    'baroque': 'classical', 'africa': 'world', 'xylophone': 'perc', 'wind': 'woodwind', 'thumb piano': 'pluck',
    'string': 'strings', 'reed': 'woodwind', 'muted': 'pluck', 'metal': 'bright', 'harpsichord': 'keys',
    'harmonica': 'woodwind', 'flute': 'woodwind', 'early music': 'classical', 'cymbal': 'cymbal', 'clean': 'clean',
    'classical': 'classical', 'chimes': 'bells', 'zither': 'strings', 'world': 'world', 'vibraphone': 'bells',
    'vibes': 'bells', 'upright': 'piano', 'twang': 'bright', 'tubular bells': 'bells', 'triangle': 'perc',
    'tam-tam': 'cymbal', 'swell': 'cinematic', 'suspended cymbal': 'cymbal', 'soft': 'soft', 'renaissance': 'classical',
    'recorder': 'woodwind', 'psaltery': 'strings', 'piano': 'piano', 'percussion': 'perc', 'ocarina': 'woodwind',
    'medieval': 'classical', 'mbira': 'pluck', 'marimba': 'perc', 'lute': 'pluck', 'latin': 'perc', 'kit': 'drums',
    'kalimba': 'pluck', 'harp': 'strings', 'hand drums': 'drums', 'handbells': 'bells', 'gong': 'cymbal', 'funk': 'funk',
    'dulcimer': 'strings', 'drone': 'texture', 'didgeridoo': 'texture', 'congas': 'perc', 'chamber': 'classical',
    'celtic': 'acoustic', 'bowed': 'strings', 'bongos': 'perc', 'blues harp': 'woodwind', 'blues': 'soul',
    'acoustic': 'acoustic', 'staccato': 'pluck', 'vibrato': 'warm', 'chromatic': 'woodwind', 'clay': 'warm',
}

def allowed():
    import os
    p = '/home/jerry/m2-runs/instruments/inst2/res/registry/tags.txt'
    return {w for l in open(p) if not l.startswith('#') for w in l.split()}

def fit(tags):
    ok = allowed()
    out = []
    for t in tags:
        w = t if t in ok else MAP.get(t)
        if w and w in ok and w not in out:
            out.append(w)
    return out[:6]
