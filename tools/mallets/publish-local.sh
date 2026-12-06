#!/bin/bash
# Prove the changed packs install the way a user gets them: list them in a scratch registry in this folder, build
# its bucket, and get each into the scratch HOME's store through it with `m2 pack get` (an @m2/ pack installs only
# from the registry: PACK-19), as the first round's publish-local.sh did. Nothing is uploaded anywhere.
set -euo pipefail
W=/home/jerry/m2-runs/instruments/inst2/mallets
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PK=/home/jerry/m2-runs/instruments/inst2/packs
PS="mallets orchestral-percussion woodwinds"
cd $W
rm -rf registry bucket regsrc
mkdir -p registry/packs regsrc build
cp /home/jerry/m2-runs/instruments/inst2/res/registry/tags.txt registry/
for p in $PS; do
  m2 registry add registry $PK/$p --source https://github.com/BreadBowlAI/music2-packs/releases/download/$p-0.1.0/$p-0.1.0.tar.gz | tail -1
done
m2 registry check registry | tail -2
# the robot builds each pending version from <sources>/<its hash>/: a copy of the pack folder (hard links: read only)
m2 registry pending registry --out bucket | while read h n v s; do cp -al $PK/${n#@m2/} regsrc/$h; done
nice -n 10 m2 registry build registry --sources regsrc --out bucket > build/registry-build.log 2>&1 || { tail -20 build/registry-build.log; exit 1; }
grep -v "^  " build/registry-build.log
# the store: take out what an earlier run (or prove.sh) put there, then get each through the registry
for p in $PS; do
  d="$HOME/Music/music2/Packs/@m2/$p"; [ -d "$d" ] && chmod -R u+w "$d"
  m2 pack remove @m2/$p 0.1.0 > /dev/null 2>&1 || true; rm -rf "$d"
done
rm -rf "$HOME/.cache/music2/registry"  # the catalog is kept a day (REG-12): this bucket is new
export M2_REGISTRY=file://$W/bucket
for p in $PS; do m2 pack get @m2/$p 2>&1 | tail -2; done
m2 pack list | grep -E "mallets|orchestral-percussion|woodwinds"
