#!/bin/bash
# Prove a pack: check, install into the scratch store, lock and check the demo song, render it
# (timed, with the most memory), and measure each instrument. Usage: prove.sh <pack>
set -e
. /home/jerry/m2-runs/instruments/world/env.sh
W=/home/jerry/m2-runs/instruments/world
P=$1
S=$W/songs/$P-demo
m2 pack check $W/packs/$P
v=$(sed -n 's/^version = "\(.*\)"/\1/p' $W/packs/$P/m2pkg.toml)
rm -rf "$HOME/Music/music2/Packs/@m2/$P/$v" 2>/dev/null || true
chmod -R u+w "$HOME/Music/music2/Packs/@m2/$P" 2>/dev/null || true
rm -rf "$HOME/Music/music2/Packs/@m2/$P"
# `m2 pack install` refuses a folder named @m2/… that isn't a version music2 comes with (PACK-19),
# so the store's copy is placed as `m2 pack get` would leave it: the folder, its listing written by
# `m2 pack build`, read-only.
D="$HOME/Music/music2/Packs/@m2/$P/$v"
mkdir -p "$(dirname "$D")"
cp -r $W/packs/$P "$D"
m2 pack build "$D" | tail -1
chmod -R a-w "$D"
rm -f $S/music2.lock
m2 pack lock $S | tail -1
m2 check $S | tail -3
mkdir -p $W/renders
/usr/bin/time -v m2 render $S $W/renders/$P-demo.wav 2> $W/renders/$P-demo.time | tail -3
grep -E "Elapsed|Maximum resident" $W/renders/$P-demo.time
$W/venv/bin/python -I $W/tools/analyse.py $S $W/renders/$P-demo.wav
