#!/bin/bash
# The two proof renders and their MP3s, and the dry versions measured. Run from the work folder.
set -e
. ./env.sh
export M2_REGISTRY=file://$W/bucket
MP3PY=/tmp/claude-1000/-home-jerry-dev-suite2-music2/c1ce6c5d-71d9-476f-b2ea-f3c22d28064c/scratchpad/venv/bin/python
$PY -I tools/music.py $W grand verb >/dev/null
$PY -I tools/music.py $W grand dry >/dev/null
for s in ballad pop ballad-dry pop-dry; do
  rm -f songs/$s/music2.lock
  timeout 300 $M2 pack lock songs/$s >/dev/null
done
for s in ballad pop; do
  timeout 900 nice -n 10 $M2 render songs/$s renders/$s.wav 2>&1 | tail -1
  timeout 300 $MP3PY -I /home/jerry/m2-runs/instruments/listen/mp3.py renders/$s.wav renders/$s.mp3 192 >/dev/null
  timeout 900 nice -n 10 $M2 render songs/$s-dry renders/probe/$s-dry.wav 2>&1 | tail -1
  $PY -I tools/songcheck.py songs/$s renders/$s.wav
  $PY -I tools/songcheck.py songs/$s-dry renders/probe/$s-dry.wav
  timeout 900 nice -n 10 $M2 listen songs/$s-dry --json > meas/$s-dry.listen.json 2>/dev/null
  timeout 900 nice -n 10 $M2 listen songs/$s --json > meas/$s.listen.json 2>/dev/null
  $PY -I -c "
import json
for f in ('meas/$s-dry.listen.json', 'meas/$s.listen.json'):
    d = json.load(open(f)); t = d['tracks']['piano']['own']; m = d['mix']
    print(f, 'piano', t['lufs'], 'LUFS, true peak', t['true_peak'], '| mix', m['lufs'], 'LUFS, true peak', m['true_peak'])"
done
ls -la renders/*.wav renders/*.mp3
