#!/bin/bash
# List the packs in a scratch registry in this work folder, build its bucket, and get them into the scratch HOME's
# store through it (an @m2/ pack installs only from the registry: PACK-19), as the first round's publish-local.sh.
set -euo pipefail
W=/home/jerry/m2-runs/instruments/inst2/guitars
PK=/home/jerry/m2-runs/instruments/inst2/packs
cd $W
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PS="${PACKS:-guitars basses world}"
rm -rf registry bucket sources build
mkdir -p registry/packs sources build && cp /home/jerry/m2-runs/instruments/inst2/res/registry/tags.txt registry/
for p in $PS; do
  m2 registry add registry $PK/$p --source https://github.com/BreadBowlAI/music2-packs/releases/download/$p-0.1.0/$p-0.1.0.tar.gz | tail -1
done
m2 registry pending registry --out bucket | while read h n v s; do cp -al $PK/${n#@m2/} sources/$h; done
nice -n 10 timeout 3000 m2 registry build registry --sources sources --out bucket > build/registry-build.log 2>&1 || { tail -20 build/registry-build.log; exit 1; }
grep -v "^  " build/registry-build.log
for p in $PS; do
  d="$HOME/Music/music2/Packs/@m2/$p"; [ -d "$d" ] && chmod -R u+w "$d"
  m2 pack remove @m2/$p 0.1.0 >/dev/null 2>&1 || true; rm -rf "$d"
done
rm -rf "$HOME/.cache/music2/registry"
export M2_REGISTRY=file://$W/bucket
for p in $PS; do m2 pack get @m2/$p 2>&1 | tail -2; done
m2 pack list | grep -E "@m2/(guitars|basses|world)" || true
