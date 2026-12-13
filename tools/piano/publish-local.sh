#!/bin/bash
# List @m2/grand-piano in a scratch registry, build its bucket, and get it into the scratch HOME's store
# through it (an @m2/ pack installs only from a registry: PACK-19). Nothing leaves this machine.
set -euo pipefail
W=/home/jerry/m2-runs/launch/pop/piano
PK=/home/jerry/m2-runs/launch/pop/packs/grand-piano
cd $W
. ./env.sh
rm -rf registry bucket regsrc build
mkdir -p registry/packs regsrc build && cp /home/jerry/dev/suite2/music2/registry/tags.txt registry/
# the upright piano (@m2/classic-keys 0.1.0, a copy of the listed one) only to compare against
CK=$W/ref/classic-keys
timeout 600 $M2 registry add registry $PK --source https://github.com/BreadBowlAI/music2-packs/releases/download/grand-piano-0.2.0/grand-piano-0.2.0.tar.gz | tail -1
timeout 600 $M2 registry add registry $CK --source https://github.com/BreadBowlAI/music2-packs/releases/download/classic-keys-0.1.0/classic-keys-0.1.0.tar.gz | tail -1
timeout 300 $M2 registry pending registry --out bucket | while read h n v s; do case $n in *grand-piano) cp -al $PK regsrc/$h;; *classic-keys) cp -al $CK regsrc/$h;; esac; done
timeout 1800 nice -n 10 $M2 registry build registry --sources regsrc --out bucket > build/registry-build.log 2>&1 || { tail -20 build/registry-build.log; exit 1; }
grep -v "^  " build/registry-build.log | tail -5
d="$HOME/Music/music2/Packs/@m2/grand-piano"; [ -d "$d" ] && chmod -R u+w "$d"
timeout 120 $M2 pack remove @m2/grand-piano 0.2.0 >/dev/null 2>&1 || true; rm -rf "$d"
rm -rf "$HOME/.cache/music2/registry"
export M2_REGISTRY=file://$W/bucket
timeout 600 $M2 pack get @m2/grand-piano 2>&1 | tail -1
timeout 60 $M2 pack list | grep -q classic-keys || timeout 600 $M2 pack get @m2/classic-keys 2>&1 | tail -1
timeout 60 $M2 pack list | grep grand-piano || true
