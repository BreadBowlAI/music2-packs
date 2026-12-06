#!/bin/bash
# Assemble the packs, list them in a scratch registry, build its bucket, and get them into the scratch HOME's store
# through it (an @m2/ pack installs only from the registry: PACK-19). Run from the work folder.
set -euo pipefail
W=$(pwd)
export HOME=$W/home M2_AUDIO=none M2_MIDI=none
M2=/home/jerry/dev/suite2/wt-rec-orch/target/release/m2
rm -rf imports packs registry bucket sources
venv/bin/python -I tools/assemble.py $M2 stage imports packs src/vsco/LICENSE | grep -v "^wrote"
mkdir -p registry/packs sources && cp /home/jerry/dev/suite2/wt-rec-orch/registry/tags.txt registry/
for p in strings brass woodwinds orchestral-percussion; do
  $M2 registry add registry packs/$p --source https://github.com/BreadBowlAI/music2-packs/releases/download/$p-0.1.0/$p-0.1.0.tar.gz | tail -1
done
$M2 registry pending registry --out bucket | while read h n v s; do cp -al packs/${n#@m2/} sources/$h; done
nice -n 10 $M2 registry build registry --sources sources --out bucket > build/registry-build.log 2>&1 || { tail -20 build/registry-build.log; exit 1; }
grep -v "^  " build/registry-build.log
grep "^  " build/registry-build.log || true
# the store: take out what an earlier run put there, then get each through the registry
for p in strings brass woodwinds orchestral-percussion; do $M2 pack remove @m2/$p 0.1.0 >/dev/null 2>&1 || true; done
rm -rf "$HOME/.cache/music2/registry"  # the catalog is kept a day (REG-12): this bucket is new
export M2_REGISTRY=file://$W/bucket
for p in strings brass woodwinds orchestral-percussion; do $M2 pack get @m2/$p 2>&1 | tail -2; done
