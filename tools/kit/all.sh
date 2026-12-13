#!/bin/bash
# Write the instruments at a level, publish the pack to the scratch registry, install it, lock the proof songs,
# render and measure. Usage: tools/all.sh <level dB>. Run from the kit folder.
set -euo pipefail
. ./env.sh
P=/home/jerry/m2-runs/launch/pop/packs/acoustic-drums
$PY -I tools/pack.py stage $P "$1" > build/pack.log
timeout 300 $M2 pack check $P
tools/publish-local.sh
for s in pieces choke repeats groove groove-split; do rm -f songs/$s/music2.lock; timeout 300 $M2 pack lock songs/$s | tail -1; done
tools/render-all.sh > build/render.log
timeout 900 nice -n 10 $M2 listen songs/groove --json > renders/groove.listen.json
$PY -I -c "
import json; m=json.load(open('renders/groove.listen.json'))['mix']; print('groove', m['lufs'], 'LUFS, true peak', m['true_peak'])"
