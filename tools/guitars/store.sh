#!/bin/bash
# Put a pack into the scratch store as `m2 pack get` would leave it (checked, its listing written, read-only).
# `m2 pack install` refuses an @m2/ pack that isn't a version music2 comes with (PACK-19).   store.sh <pack>
set -e
W=/home/jerry/m2-runs/instruments/inst2/guitars
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PK=/home/jerry/m2-runs/instruments/inst2/packs
P=$1
m2 pack check $PK/$P
v=$(sed -n 's/^version = "\(.*\)"/\1/p' $PK/$P/m2pkg.toml)
D="$HOME/Music/music2/Packs/@m2/$P/$v"
chmod -R u+w "$HOME/Music/music2/Packs/@m2/$P" 2>/dev/null || true
rm -rf "$HOME/Music/music2/Packs/@m2/$P"
mkdir -p "$(dirname "$D")"
cp -r $PK/$P "$D"
m2 pack build "$D" | tail -1
chmod -R a-w "$D"
