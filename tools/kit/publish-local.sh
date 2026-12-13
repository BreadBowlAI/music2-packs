#!/bin/bash
# List the pack in a scratch registry, build its bucket, and get it into the scratch HOME's store through it
# (an @m2/ pack installs only from a registry: PACK-19), as the other library tracks do. Run from the kit folder.
set -euo pipefail
W=/home/jerry/m2-runs/launch/pop/kit
cd $W
. ./env.sh
P=/home/jerry/m2-runs/launch/pop/packs/acoustic-drums
rm -rf registry bucket regsrc build
mkdir -p registry/packs regsrc build && cp /home/jerry/dev/suite2/music2/registry/tags.txt registry/
timeout 600 $M2 registry add registry $P --source https://github.com/BreadBowlAI/music2-packs/releases/download/acoustic-drums-0.1.0/acoustic-drums-0.1.0.tar.gz | tail -1
timeout 300 $M2 registry pending registry --out bucket | while read h n v s; do cp -al $P regsrc/$h; done
timeout 1800 nice -n 10 $M2 registry build registry --sources regsrc --out bucket > build/registry-build.log 2>&1 || { tail -20 build/registry-build.log; exit 1; }
grep -v "^  " build/registry-build.log
d="$HOME/Music/music2/Packs/@m2/acoustic-drums"; [ -d "$d" ] && chmod -R u+w "$d"
$M2 pack remove @m2/acoustic-drums 0.1.0 >/dev/null 2>&1 || true; rm -rf "$d"
rm -rf "$HOME/.cache/music2/registry"
export M2_REGISTRY=file://$W/bucket
timeout 600 $M2 pack get @m2/acoustic-drums 2>&1 | tail -2
$M2 pack list | grep acoustic-drums
