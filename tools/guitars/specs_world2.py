"""The sitar for @m2/world (the first round's pack, copied to inst2/packs/world): Dr. Narayan Bhagawan Raikar's
recordings, from the Discord SFZ GM Bank (CC0)."""
import sources2 as S

PACK = 'world'

SITAR = dict(id='sitar', pack=PACK, label='Sitar', category='World',
             description='A sitar, the long-necked Indian lute: bright, buzzing plucks with its sympathetic strings ringing on',
             tags=['world', 'pluck', 'strings', 'bright'],
             collect=S.sitar, soft_layer=dict(mult=6, lo=1500, hi=5000),
             rename=lambda r: f"sitar_{r['note']}" + ('_soft' if r.get('darken') else ''),
             layers={1: (1, 64), 2: (65, 127)}, mono=True, ext=(2, 2),
             trim=dict(pre_ms=2, tail_db=-42, max_s=5.0, fade_frac=0.25, fade_min=0.3, fade_max=1.25),
             pitch=dict(len=0.7, skip=0.1), level=dict(vt=0.6, steps=(1.0, 2.5), clip_db=12, keyboard_flat=0.5),
             hand=dict(mode='gate', release=1.5, voices=16),
             why=('Set by hand: 26 notes recorded, the white keys from C2 to G5; a black key plays the white key above it, a\n'
                  'semitone lower; '
                  'each retuned to within a few cents and its level evened out; one dynamic was recorded, so soft notes (below\n'
                  'velocity 0.51) play it through a gentle low-pass, as its SFZ\'s filter opened with velocity; its sympathetic\n'
                  'strings ring on 1.5 s after the key is let go, as its SFZ has it; tails cut at 5 s, faded.'),
             source='Discord SFZ GM Bank (Dr. Narayan Bhagawan Raikar)',
             licence='/home/jerry/m2-runs/instruments/inst2/sources/discord-sfz-gm-bank/CC0-1.0-LEGALCODE.txt',
             demo=dict(held=50),
             credit_short='Dr. Narayan Bhagawan Raikar\'s sitar, from the Discord SFZ GM Bank (CC0)',
             credit='Sitar: recorded and contributed by Dr. Narayan Bhagawan Raikar to the Discord SFZ GM Bank '
                    '(https://github.com/sfzinstruments/Discord-SFZ-GM-Bank, commit 7a9c478, `Discord GM/Melodic/105-Sitar`): '
                    '"// License: CC0, Dr. Narayan Bhagawan Raikar" (its Sitar.sfz). CC0 1.0.')

INSTRUMENTS = [SITAR]
