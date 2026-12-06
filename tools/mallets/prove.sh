#!/bin/bash
# Prove a pack while working on it: check it, put it in the scratch store as `m2 pack get` would leave it (an @m2/
# pack installs only from the registry, PACK-19: publish-local.sh proves that way at the end), write and lock its
# demo song, check it, render it (timed, with the most memory), and measure each instrument.
#   prove.sh <pack> [id ...]
set -euo pipefail
W=/home/jerry/m2-runs/instruments/inst2/mallets
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PY=/home/jerry/m2-runs/instruments/world/venv/bin/python
PK=/home/jerry/m2-runs/instruments/inst2/packs
P=$1; shift
S=$W/songs/$P-demo
cd $W
m2 pack check $PK/$P
v=$(sed -n 's/^version = "\(.*\)"/\1/p' $PK/$P/m2pkg.toml)
D="$HOME/Music/music2/Packs/@m2/$P/$v"
[ -d "$HOME/Music/music2/Packs/@m2/$P" ] && chmod -R u+w "$HOME/Music/music2/Packs/@m2/$P"
rm -rf "$HOME/Music/music2/Packs/@m2/$P"
mkdir -p "$(dirname "$D")"
cp -r $PK/$P "$D"
m2 pack build "$D" | tail -1
chmod -R a-w "$D"
rm -rf $S
$PY -I tools/demo.py $P "$@"
m2 pack lock $S | tail -1
m2 check $S 2>&1 | tail -3
mkdir -p $W/renders/$P $W/build
/usr/bin/time -v nice -n 10 m2 render $S $W/renders/$P-demo.wav 2> $W/build/time-$P.txt | tail -1
grep -E "Elapsed|Maximum resident" $W/build/time-$P.txt
$PY -I tools/analyse.py $P $W/renders/$P-demo.wav
