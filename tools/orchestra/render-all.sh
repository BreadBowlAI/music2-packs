#!/bin/bash
# Each pack's demo song: write it, lock it, check it, render it (timed), measure it. Run from the work folder.
set -euo pipefail
W=$(pwd)
export HOME=$W/home M2_AUDIO=none M2_MIDI=none
M2=/home/jerry/dev/suite2/wt-rec-orch/target/release/m2
for p in ${@:-strings brass woodwinds orchestral-percussion}; do
  S=songs/$p-demo
  rm -rf $S
  venv/bin/python -I tools/demo.py stage $p $S
  $M2 pack lock $S > /dev/null
  for d in $S/data/*/; do [ -f $d/notes.json ] && $M2 fix $S data/$(basename $d)/notes.json assign-clip-ids > /dev/null; done
  $M2 check $S 2>&1 | grep -E "^(error|problem)" && exit 1 || true
  /usr/bin/time -v $M2 render $S renders/$p-demo.wav 2> build/time-$p.txt | tail -1
  grep -E "Elapsed|Maximum resident" build/time-$p.txt
  timeout 900 $M2 listen $S > build/listen-$p.txt 2>&1
  venv/bin/python -I tools/check_render.py renders/$p-demo.wav $S.plan.json --stage stage --json build/check-$p.json > build/check-$p.txt
done
