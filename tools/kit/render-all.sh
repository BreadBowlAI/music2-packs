#!/bin/bash
# Render every proof song, and each part of the pieces song to renders/<part>.wav. Run from the kit folder.
set -euo pipefail
. ./env.sh
mkdir -p renders
for s in groove groove-split choke repeats; do
  timeout 900 nice -n 10 $M2 render songs/$s renders/$s.wav 2>&1 | tail -1
done
$PY -I -c "
import json
for s in json.load(open('songs/pieces/segments.json')):
    print(s['part'], s['from_s'], s['seconds'])
" | while read part from secs; do
  timeout 600 nice -n 10 $M2 render songs/pieces renders/$part.wav --from $from --seconds $secs 2>&1 | tail -1
done
