#!/bin/bash
# Re-lock and render the probe songs, then measure them. Run from the work folder.
set -e
. ./env.sh
export M2_REGISTRY=file://$W/bucket
for s in ${@:-grand-keys grand-layers grand-chords}; do
  rm -f songs/$s/music2.lock
  timeout 300 $M2 pack lock songs/$s >/dev/null
  timeout 1200 nice -n 10 $M2 render songs/$s renders/probe/$s.wav 2>&1 | tail -1
done
