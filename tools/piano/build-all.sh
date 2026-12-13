#!/bin/bash
# Build the pack from the Salamander source, list it in the scratch registry, install it, and
# measure it: every key at three velocities, every layer, chords. Run from the work folder.
set -e
. ./env.sh
S=/home/jerry/m2-runs/launch/pop/sources/salamander-v3-48k/x/SalamanderGrandPianoV3_48khz24bit/48khz24bit
P=/home/jerry/m2-runs/launch/pop/packs/grand-piano
timeout 900 nice -n 10 $PY -I tools/partials.py $S wav --apply-list meas/restore.json | tail -1
RESTORE=meas/restore.json timeout 1800 nice -n 10 $PY -I tools/build.py $S $P | tail -1
timeout 600 $M2 pack check $P
timeout 2400 tools/publish-local.sh 2>&1 | grep -E "got @m2/grand|error" || true
tools/render-probes.sh grand-keys grand-layers grand-chords
$PY -I tools/check.py renders/probe/grand-keys.wav probes/notes.json keys meas/grand-keys.csv
$PY -I tools/check.py renders/probe/grand-layers.wav probes/notes.json layers meas/grand-layers.csv
$PY -I tools/summary.py meas/grand-keys.csv
$PY -I tools/samplecheck.py $P
timeout 1200 nice -n 10 $PY -I tools/tailcheck.py $P/samples/grand-piano | awk -F', ' '{ if ($3+0 >= 0.5 || NR == 1) print }'
