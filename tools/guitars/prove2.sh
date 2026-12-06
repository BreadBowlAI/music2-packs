#!/bin/bash
# Prove a pack: check it, install it into the scratch store as `m2 pack get` would leave it, lock and check its
# demo song, render it (timed, with the most memory) and measure each instrument's part.
# Usage: prove2.sh <pack>   (renders/<pack>/<sound>.wav, renders/<pack>-demo.wav)
set -e
W=/home/jerry/m2-runs/instruments/inst2/guitars
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PK=/home/jerry/m2-runs/instruments/inst2/packs
P=$1
S=$W/songs/$P-demo
$W/tools/store.sh $P
rm -f $S/music2.lock
m2 pack lock $S | tail -1
m2 check $S | tail -2
mkdir -p $W/renders/$P
/usr/bin/time -v m2 render $S $W/renders/$P-demo.wav 2> $W/renders/$P-demo.time | tail -1
grep -E "Elapsed|Maximum resident" $W/renders/$P-demo.time
/home/jerry/m2-runs/instruments/world/venv/bin/python -I $W/tools/analyse2.py $S $W/renders/$P-demo.wav $W/renders/$P
